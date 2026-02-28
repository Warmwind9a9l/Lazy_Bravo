# modules/cover_generator.py
from pathlib import Path
import os
import re
import pythoncom
from photoshop import Session

def clean_val(val):
    """清洗路径和文字中的不可见字符（如 \xa0），防止 COM 报错"""
    if not val: return ""
    val = re.sub(r'[\u00a0\u1680\u180e\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]', ' ', str(val))
    return val.replace('\n', '').replace('\r', '').strip()

def _replace_text(layer, new_text):
    """修改文字图层内容"""
    try:
        # 必须确保 new_text 是干净的字符串
        layer.textItem.contents = str(new_text).strip()
    except Exception as e:
        print(f"⚠️ 修改图层 {layer.name} 失败: {e}")

def _replace_smart_object(ps, layer_name, new_img):
    """利用 JS 脚本替换智能对象内容并按比例缩放填充"""
    new_img_js = str(new_img).replace("\\", "/").replace("'", "\\'")
    js = f"""
    var doc = app.activeDocument;
    try {{
        var so = doc.layers.getByName('{layer_name}');
        if (so && so.kind === LayerKind.SMARTOBJECT) {{
            app.activeDocument.activeLayer = so;
            var desc = new ActionDescriptor();
            desc.putPath(charIDToTypeID('null'), new File('{new_img_js}'));
            executeAction(stringIDToTypeID('placedLayerReplaceContents'), desc, DialogModes.NO);
            
            // 自动缩放填充逻辑
            var cw = doc.width.as('px');
            var ch = doc.height.as('px');
            var sb = so.bounds;
            var sw = sb[2] - sb[0];
            var sh = sb[3] - sb[1];
            var scale = Math.max(cw/sw, ch/sh) * 100;
            so.resize(scale, scale, AnchorPosition.MIDDLECENTER);
        }}
    }} catch(e) {{
        // 如果图层找不到，静默跳过
    }}
    """
    ps.app.doJavaScript(js)

def run(info=None):
    """
    接收 Flask 传来的项目 info 字典。
    必须在 Flask 路由中使用线程锁 ps_lock 调用此函数。
    """
    if not info:
        print("❌ 错误：未接收到有效的 info 字典")
        return

    # 1. 核心：在 Flask 线程中初始化 COM 套间
    pythoncom.CoInitialize()

    try:
        # 2. 路径清洗与准备
        psd_template = Path("D:/AAA工作区/自动化/projectLazy/resources/抖音封面竖.psd")
        
        save_dir_raw = clean_val(info.get("封面文件夹绝对路径"))
        result_dir_raw = clean_val(info.get("成品文件夹路径"))
        
        save_dir = Path(save_dir_raw)
        result_dir = Path(result_dir_raw)
        result_dir.mkdir(parents=True, exist_ok=True)

        # 查找封面文件夹下的第一张 JPG 素材
        jpg_files = sorted(save_dir.glob("*.jpg"))
        if not jpg_files:
            print(f"❌ 错误：在 {save_dir} 未找到任何素材图片")
            return
        image_path = str(jpg_files[0])

        # 3. 启动 PS 会话
        with Session() as ps:
            print(f"⌛ 正在处理: {info['车型']}...")
            
            # 使用 str(Path) 确保路径格式兼容
            doc = ps.app.open(str(psd_template))

            # 4. 执行替换逻辑
            for lyr in doc.layers:
                name = lyr.name.strip()
                if name == "标题":
                    _replace_text(lyr, info["车型"])
                elif name == "副标题":
                    _replace_text(lyr, info["服务/角色"])

            # 替换背景图（智能对象）
            _replace_smart_object(ps, "背景汽车", image_path)

            # 5. 统一导出
            base_name = f"{info['车型']}_{info['服务/角色']}_封面"
            
            # 定义三种存储路径
            out_psd = save_dir / f"{base_name}.psd"
            out_jpg = save_dir / f"{base_name}.jpg"
            res_jpg = result_dir / f"{base_name}.jpg"

            # 执行导出
            # A. 保存 PSD 到封面文件夹
            doc.saveAs(str(out_psd), ps.PhotoshopSaveOptions())
            
            # B. 保存 JPG 到封面文件夹
            doc.saveAs(str(out_jpg), ps.JPEGSaveOptions(quality=12), True)
            
            # C. 保存 JPG 到成品文件夹
            doc.saveAs(str(res_jpg), ps.JPEGSaveOptions(quality=12), True)

            print(f"✅ 成功生成项目: {base_name}")
            print(f"   [PSD] -> {out_psd}")
            print(f"   [JPG] -> {res_jpg}")

            # 关闭文档（2 代表不保存对原始模板 PSD 的修改）
            doc.close(2)

    except Exception as e:
        print(f"🔥 执行异常: {e}")
        raise e
    finally:
        # 6. 核心：释放 COM 资源，防止下次任务 RPC 失败
        pythoncom.CoUninitialize()

if __name__ == "__main__":
    # 模拟 Flask 调用进行本地测试
    test_info = {
        "车型": "测试车型",
        "服务/角色": "第0期",
        "封面文件夹绝对路径": r"D:\MyCreativeProjects\2026\01\0131_测试\02_封面",
        "成品文件夹路径": r"D:\MyCreativeProjects\2026\01\0131_测试\03_成品"
    }
    # 测试前请确保文件夹存在且有张图片
    run(test_info)