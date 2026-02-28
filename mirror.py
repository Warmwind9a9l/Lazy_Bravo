import cv2
import numpy as np
from scipy.spatial import Delaunay
import random
import os

def broken_mirror_effect(image_path, num_points=250, offset_range=8):
    # --- 1. 兼容中文路径的读取方式 ---
    try:
        img_array = np.fromfile(image_path, dtype=np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    except Exception as e:
        print(f"读取图片出错: {e}")
        return None

    if img is None:
        return None
    
    h, w = img.shape[:2]
    
    # --- 2. 生成随机碎片顶点 ---
    # 包含四个角和边缘中点，确保画面边缘不留黑边
    points = np.array([
        [0, 0], [w, 0], [0, h], [w, h],
        [w//2, 0], [w//2, h], [0, h//2], [w, h//2]
    ])
    random_points = np.column_stack([
        np.random.randint(0, w, num_points),
        np.random.randint(0, h, num_points)
    ])
    points = np.vstack([points, random_points])

    # --- 3. 德劳内三角化生成碎片网格 ---
    tri = Delaunay(points)
    canvas = np.zeros_like(img)

    # --- 4. 处理每一个三角形碎片 ---
    for triangle in tri.simplices:
        pts = points[triangle].astype(np.int32)
        
        # 计算随机位移 (dx, dy)
        dx = random.randint(-offset_range, offset_range)
        dy = random.randint(-offset_range, offset_range)
        
        # 创建遮罩
        mask = np.zeros((h, h if h>w else w), dtype=np.uint8) # 这里的尺寸需覆盖位移
        mask = np.zeros((h, w), dtype=np.uint8)
        cv2.fillConvexPoly(mask, pts, 255)
        
        # 提取当前碎片区域
        fragment = cv2.bitwise_and(img, img, mask=mask)
        
        # 随机微调亮度 (让镜面反光不一致，更有质感)
        brightness = random.uniform(0.9, 1.1)
        fragment = cv2.convertScaleAbs(fragment, alpha=brightness, beta=0)
        
        # 平移变换矩阵
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        shifted_fragment = cv2.warpAffine(fragment, M, (w, h))
        
        # 合并到画布（使用 cv2.max 避免重叠处亮度异常叠加）
        canvas = cv2.max(canvas, shifted_fragment)

    # --- 5. 绘制裂纹线条 ---
    for triangle in tri.simplices:
        pts = points[triangle].astype(np.int32)
        # 绘制半透明感的浅灰色裂缝
        cv2.polylines(canvas, [pts], True, (180, 180, 180), 1, cv2.LINE_AA)

    return canvas

# --- 执行脚本 ---
if __name__ == "__main__":
    # !!! 请在这里修改你的图片文件名 !!!
    # 比如：'test.jpg' 或 'D:/AAA工作区/自动化/Lazy_Bravo/pic.png'
    input_image = 'P1020537.JPG' 

    # 自动获取当前脚本所在目录，防止路径找不到
    current_dir = os.path.dirname(os.path.abspath(__file__))
    target_path = os.path.join(current_dir, input_image)

    print(f"正在尝试处理: {target_path}")

    if not os.path.exists(target_path):
        print("【错误】找不到图片文件！请检查图片是否放在了 Lazy_Bravo 文件夹里。")
    else:
        output = broken_mirror_effect(target_path, num_points=300, offset_range=6)
        
        if output is not None:
            cv2.imshow('Shattered Mirror Effect', output)
            print("处理成功！按任意键关闭窗口。")
            
            # 如果想保存结果，可以取消下面这行的注释
            cv2.imencode('.jpg', output)[1].tofile('result.jpg')
            
            cv2.waitKey(0)
            cv2.destroyAllWindows()