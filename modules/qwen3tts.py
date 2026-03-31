# modules/qwen3tts.py
import os
# 设置 Hugging Face 镜像站
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

import time
import torch
import soundfile as sf
import logging
import threading
from qwen_tts import Qwen3TTSModel
from pathlib import Path

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# 1. 选择设备（有GPU用GPU，否则用CPU）
device = "cuda:0" if torch.cuda.is_available() else "cpu"
torch_dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32

# 2. 加载模型（首次运行会自动下载模型）
model_id = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
model = None
model_lock = threading.Lock()  # 线程锁保护 model

def load_model():
    """加载模型（带线程锁保护）"""
    global model
    with model_lock:
        if model is not None:
            return 0  # 已加载，直接返回
        start_time = time.time()
        model = Qwen3TTSModel.from_pretrained(
            model_id,
            device_map=device,
            dtype=torch_dtype,
        )
        load_time = time.time() - start_time
        return load_time

def preload_model():
    """启动时预加载模型，避免首次调用延迟"""
    global model
    with model_lock:
        if model is not None:
            logger.info("TTS模型已加载，跳过预加载")
            return 0
    load_time = load_model()
    logger.info(f"TTS模型预加载完成，耗时: {load_time:.2f}秒")
    return load_time

# 3. 定义生成语音函数
def generate_voice(text, ref_audio, ref_text, instruct="", language="Chinese", output_file=None):
    """生成语音克隆

    Args:
        text: 要生成的文本
        ref_audio: 参考音频文件路径
        ref_text: 参考音频对应的文本
        instruct: 生成指令
        language: 语言
        output_file: 输出文件路径

    Returns:
        dict: 包含生成结果和耗时信息
    """
    load_model()  # 确保模型已加载

    first_time = time.time()

    with model_lock:
        wavs, sr = model.generate_voice_clone(
            text=text,
            instruct=instruct,
            language=language,
            ref_audio=ref_audio,
            ref_text=ref_text,
        )

    end_time = time.time()
    all_time = end_time - first_time
    voice_duration = len(wavs[0]) / sr
    
    # 保存文件
    if output_file:
        sf.write(output_file, wavs[0], sr)
    
    # 计算生成一秒语音所需的时间
    time_per_second = all_time / voice_duration if voice_duration > 0 else 0
    
    return {
        "wavs": wavs,
        "sr": sr,
        "voice_duration": voice_duration,
        "generate_time": all_time,
        "time_per_second": time_per_second
    }

def generate_from_file(text_file, output_file, ref_audio=None, ref_text=None, instruct=""):
    """从文本文件生成语音
    
    Args:
        text_file: 文本文件路径
        output_file: 输出音频文件路径
        ref_audio: 参考音频文件路径，默认使用默认参考音频
        ref_text: 参考音频对应的文本，默认使用默认参考文本
        instruct: 生成指令
        
    Returns:
        dict: 包含生成结果和耗时信息
    """
    # 使用默认参考音频和文本
    if ref_audio is None:
        ref_audio = str(Path(__file__).parent.parent / 'resources' / '参考音色降噪.WAV')
    if ref_text is None:
        ref_text = "从摄像头定位到最后的拼接调校，每一个角度都经过反复校准。"
    
    # 从文本文件读取text
    try:
        with open(text_file, 'r', encoding='utf-8') as f:
            text = f.read().strip()
    except FileNotFoundError:
        raise FileNotFoundError(f"文本文件不存在: {text_file}")
    
    # 生成语音
    result = generate_voice(
        text=text,
        ref_audio=ref_audio,
        ref_text=ref_text,
        instruct=instruct,
        output_file=output_file
    )
    
    return result

# 4. 运行生成
if __name__ == "__main__":
    load_time = load_model()
    print(f"模型加载耗时: {load_time:.2f} 秒")
    
    # 示例1：使用默认参数从文本文件生成
    print("\n=== 从文本文件生成语音 ===")
    try:
        result = generate_from_file(
            text_file="text.txt",
            output_file="output_from_file.wav",
            instruct="要有起伏"
        )
        print(f"语音生成耗时: {result['generate_time']:.2f} 秒")
        print(f"生成的语音时长: {result['voice_duration']:.2f} 秒")
        print(f"生成一秒语音所需时间: {result['time_per_second']:.2f} 秒")
    except FileNotFoundError as e:
        print(f"错误: {e}")
        print("请创建text.txt文件并写入要转换的文本")
    
    # 示例2：直接调用generate_voice函数
    print("\n=== 直接调用生成语音 ===")
    ref_audio = str(Path(__file__).parent.parent / 'resources' / '参考音色降噪.WAV')
    ref_text = "从摄像头定位到最后的拼接调校，每一个角度都经过反复校准。"
    text = """为什么现在的特斯拉Model 3车主，刚提车就点名要贴BOP风狂者？"""
    instruct_prompt = "要有起伏，有情感"
    
    result = generate_voice(
        text=text,
        ref_audio=ref_audio,
        ref_text=ref_text,
        instruct=instruct_prompt,
        output_file="output_direct.wav"
    )
    
    print(f"语音生成耗时: {result['generate_time']:.2f} 秒")
    print(f"生成的语音时长: {result['voice_duration']:.2f} 秒")
    print(f"生成一秒语音所需时间: {result['time_per_second']:.2f} 秒")