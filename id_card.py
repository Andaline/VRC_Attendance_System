from PIL import Image, ImageDraw, ImageFont
from datetime import datetime, timedelta
import os

def generate_id_card(emp_id, name, dept, qr_path, photo_path, layout=None):
    FRONT_T = "template/template_front.png"
    BACK_T = "template/template_back.png"
    PRIMARY_COLOR = "#1f4fa3"
    DEPT_COLOR = "#1f4fa3"
    
    if not os.path.exists(FRONT_T):
        return None, None, None
    img = Image.open(FRONT_T).convert("RGBA")
    W, H = img.size
    draw = ImageDraw.Draw(img)
    
    expiry_date = (datetime.now() + timedelta(days=730)).strftime("%d/%m/%Y")

    try:
        font_name = ImageFont.truetype("arialbd.ttf", 48)
        font_role = ImageFont.truetype("arial.ttf", 32)
        font_id_front = ImageFont.truetype("arial.ttf", 34)
        font_id_back = ImageFont.truetype("arial.ttf", 25)
        font_expiry = ImageFont.truetype("arial.ttf", 22)
    except:
        font_name = font_role = font_id_front = font_id_back = font_expiry = ImageFont.load_default()

    def center_x(text, font):
        bbox = draw.textbbox((0,0), text, font=font)
        return (W - (bbox[2] - bbox[0])) // 2

    photo_size = 335 
    photo_x = (W // 2) - (photo_size // 2)
    photo_y = 310 
    
    if photo_path and os.path.exists(photo_path):
        photo = Image.open(photo_path).resize((photo_size, photo_size)).convert("RGBA")
        mask = Image.new("L", (photo_size, photo_size), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.ellipse((0, 0, photo_size, photo_size), fill=255)
        photo.putalpha(mask)
        img.paste(photo, (photo_x, photo_y), photo)
    else:
        initials = "".join([n[0] for n in name.split()[:2]]).upper()
        draw.ellipse((photo_x, photo_y, photo_x+photo_size, photo_y+photo_size), fill="#e0e0e0")
        font_init = ImageFont.truetype("arialbd.ttf", 100)
        draw.text((W//2, photo_y + (photo_size//2)), initials, fill=PRIMARY_COLOR, font=font_init, anchor="mm")

    draw.ellipse((photo_x-5, photo_y-5, photo_x+photo_size+5, photo_y+photo_size+5), outline=PRIMARY_COLOR, width=10)
    
    draw.text((center_x(name.upper(), font_name), 670), name.upper(), fill=PRIMARY_COLOR, font=font_name)
    
    draw.line((250, 725, 550, 725), fill=PRIMARY_COLOR, width=2)
    display_dept = dept[:3].upper()
    draw.text((center_x(display_dept, font_role), 740), display_dept, fill=DEPT_COLOR, font=font_role)

    qr_size_front = 280
    if os.path.exists(qr_path):
        qr = Image.open(qr_path).convert("RGBA").resize((qr_size_front, qr_size_front))
        qr_x_f = (W // 2) - (qr_size_front // 2)
        qr_y_f = 770
        # Passing 'qr' as the third argument ensures transparency
        img.paste(qr, (qr_x_f, qr_y_f), qr)
    
    footer_front_y = 1080
    line_width_front = 2
    text_bbox_f = draw.textbbox((0, 0), emp_id, font=font_id_front)
    text_w_f = text_bbox_f[2] - text_bbox_f[0]
    text_h_f = text_bbox_f[3] - text_bbox_f[1]
    
    line_spacing_f = 6 
    f_line_start_x = (W // 2) - (text_w_f // 2)
    f_line_end_x = (W // 2) + (text_w_f // 2)
    f_upper_line_y = footer_front_y - (text_h_f // 2) - line_spacing_f
    f_lower_line_y = footer_front_y + (text_h_f // 2) + line_spacing_f
    
    draw.line((f_line_start_x, f_upper_line_y, f_line_end_x, f_upper_line_y), fill=PRIMARY_COLOR, width=line_width_front)
    draw.text((center_x(emp_id, font_id_front), footer_front_y - (text_h_f // 2)), emp_id, fill=PRIMARY_COLOR, font=font_id_front)
    draw.line((f_line_start_x, f_lower_line_y, f_line_end_x, f_lower_line_y), fill=PRIMARY_COLOR, width=line_width_front)

    expiry_y = 1135 
    draw.text((W//2, expiry_y), f"EXPIRY: {expiry_date}", fill=PRIMARY_COLOR, font=font_expiry, anchor="mm")
    
    os.makedirs("id_cards", exist_ok=True)
    front_path = f"id_cards/{emp_id}_front.png"
    img.save(front_path)

    back = Image.open(BACK_T).convert("RGBA") if os.path.exists(BACK_T) else Image.open(FRONT_T).convert("RGBA")
    W, H = back.size

    if photo_path and os.path.exists(photo_path):
        ghost = Image.open(photo_path).convert("RGBA").resize((450, 450))

        datas = ghost.getdata()
        new_data = []
        for item in datas:
            # Ensure item is a tuple with at least 3 components (RGBA)
            if isinstance(item, (tuple, list)) and len(item) >= 3:
                if item[0] > 180: 
                    new_data.append((255, 255, 255, 0)) 
                else:
                    new_data.append((item[0], item[1], item[2], 30)) 
            else:
                new_data.append((255, 255, 255, 0))
        
        ghost.putdata(new_data)

        ghost_x = (W // 2) - (450 // 2)
        ghost_y = 390 
        back.paste(ghost, (ghost_x, ghost_y), ghost)

    draw_back = ImageDraw.Draw(back)
    
    qr_size_back = 200
    if os.path.exists(qr_path):
        qr_back = Image.open(qr_path).convert("RGBA").resize((qr_size_back, qr_size_back))
        qr_x_b = (W // 2) - (qr_size_back // 2)
        qr_y_b = 860
        back.paste(qr_back, (qr_x_b, qr_y_b), qr_back)

    footer_center_y = 1085
    line_width = 2
    text_bbox = draw_back.textbbox((0, 0), emp_id, font=font_id_back)
    text_w = text_bbox[2] - text_bbox[0]
    text_h = text_bbox[3] - text_bbox[1]
    
    line_spacing = 6 
    line_start_x = (W // 2) - (text_w // 2)
    line_end_x = (W // 2) + (text_w // 2)
    upper_line_y = footer_center_y - (text_h // 2) - line_spacing
    lower_line_y = footer_center_y + (text_h // 2) + line_spacing
    
    draw_back.line((line_start_x, upper_line_y, line_end_x, upper_line_y), fill=PRIMARY_COLOR, width=line_width)
    draw_back.text((center_x(emp_id, font_id_back), footer_center_y - (text_h // 2)), emp_id, fill=PRIMARY_COLOR, font=font_id_back)
    draw_back.line((line_start_x, lower_line_y, line_end_x, lower_line_y), fill=PRIMARY_COLOR, width=line_width)

    back_path = f"id_cards/{emp_id}_back.png"
    back.save(back_path)

    return front_path, back_path, None