import os
import qrcode
from PIL import Image

def generate_qr(emp_id, color="#1f4fa3"):
    # 1. Ensure the folder exists
    if not os.path.exists("qrcodes"):
        os.makedirs("qrcodes")

    qr = qrcode.QRCode(box_size=10, border=1)
    qr.add_data(emp_id)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white").convert("RGBA")
    
    datas = img.getdata()
    new_data = []

    rgb_color = tuple(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))

    for item in datas:
        if item[0] < 100: 
            new_data.append(rgb_color + (255,))
        else:
            new_data.append((255, 255, 255, 0))

    img.putdata(new_data)
    
    path = f"qrcodes/{emp_id}.png"
    img.save(path)
    return path