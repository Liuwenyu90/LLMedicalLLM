# -*- coding: utf-8 -*-

import os
import cv2
import json
from paddleocr import PPStructure,save_structure_res
from paddleocr.ppstructure.recovery.recovery_to_doc import sorted_layout_boxes, convert_info_docx
from copy import deepcopy
# 中文测试图
table_engine = PPStructure(recovery=True,lang='ch')

image_path = r'C:\Users\Administrator\Desktop\python\OCR_jiang\OtherMethod_\imgs\imgs'
image_path = r'C:\Users\Administrator\Desktop\python\OCR_jiang\OtherMethod_\imgs\imgs'
save_folder = r'C:\Users\Administrator\Desktop\python\OCR_jiang\OtherMethod_\txts'


def img2docx(img_path):
    text = []
    imgs = os.listdir(img_path)
    for img_name in imgs:
        full_img_path = os.path.join(img_path, img_name)
        print(full_img_path)
        img = cv2.imread(full_img_path)  # Read the file
        if img is None:  # Check if the image was read correctly
            print(f"Error: Unable to load image {full_img_path}. The file might be missing or corrupted.")
            continue  # Skip the current image and continue with the next one

        result = table_engine(img)

        save_structure_res(result, save_folder, os.path.basename(img_path).split('.')[0])

        h, w, _ = img.shape
        res = sorted_layout_boxes(result, w)
        convert_info_docx(img, res, save_folder, os.path.basename(img_path).split('.')[0])


        for line in res:
            line.pop('img', None)  # Use line.pop with a default value to avoid KeyError
            print(line)
            for pra in line['res']:
                print(f"---->{pra}")
                if isinstance(pra,dict) and ('text' in pra.keys()):
                    text.append(pra['text'])
            text.append('\n')
        with open('txts/res.txt', 'w', encoding='utf-8') as f:
            f.write('\n'.join((text)))

img2docx(image_path)
