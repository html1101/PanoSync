import os
import cv2 
import lib.Equirec2Perspec as E2P
import lib.Perspec2Equirec as P2E
import lib.multi_Perspec2Equirec as m_P2E
import glob
import argparse
import json

def pers2equir():
    #
    # FOV unit is degree
    # theta is z-axis angle(right direction is positive, left direction is negative)
    # phi is y-axis angle(up direction positive, down direction negative)
    # height and width is output image dimension
    #
    
    input_dir = './images'
    output_dir = './output'

    width = 720*4
    height = 480*4

    if not os.path.exists(output_dir):
        os.mkdir(output_dir)
    
    # Read file of positions
    f = json.loads(open("imagePositions.json", "r").read())

    inputs = [F"{input_dir}/image-{i}.jpg" for i in range(1, 28)]
    # FTP - FOV, theta (x), phi (y)
    positions = [[58.7, position['x'], position['y']] for position in f][:len(inputs)]

    print("Positions: ", positions[:10], inputs[:10], len(f), len(inputs))

    # this can turn cube to panorama
    equ = m_P2E.Perspective(inputs,
                            positions)
    
    img = equ.GetEquirec(height,width)  
    print(img.shape)
    cv2.imwrite(output_dir + '/output8.png', img)

if __name__ == '__main__':
    pers2equir()
