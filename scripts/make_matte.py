"""Generate a temporally smoothed person alpha matte video with MediaPipe."""
import argparse
import subprocess
import time
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_video", help="Input vertical or horizontal video")
    parser.add_argument("output_matte", help="Output grayscale H.264 matte video (fg_matte.mp4)")
    parser.add_argument("--model", default="selfie_segmenter.tflite", help="Path to selfie_segmenter.tflite")
    args = parser.parse_args()

    base_options = python.BaseOptions(model_asset_path=args.model)
    options = vision.ImageSegmenterOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.VIDEO,
        output_confidence_masks=True,
        output_category_mask=False,
    )

    cap = cv2.VideoCapture(args.input_video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "gray",
        "-s", f"{w}x{h}", "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "16",
        "-pix_fmt", "yuv420p",
        args.output_matte,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    prev_mask = None
    t0 = time.time()

    with vision.ImageSegmenter.create_from_options(options) as segmenter:
        idx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            ts_ms = int(round(idx * 1000.0 / fps))
            result = segmenter.segment_for_video(mp_img, ts_ms)

            conf = result.confidence_masks[0].numpy_view()
            if conf.ndim == 3:
                conf = conf[:, :, 0]
            if conf.shape != (h, w):
                conf = cv2.resize(conf, (w, h), interpolation=cv2.INTER_LINEAR)

            mask = np.clip((conf - 0.35) / 0.35, 0.0, 1.0)
            smooth = mask if prev_mask is None else (0.65 * mask + 0.35 * prev_mask)
            prev_mask = smooth

            m_u8 = (smooth * 255.0).astype(np.uint8)
            m_u8 = cv2.morphologyEx(m_u8, cv2.MORPH_CLOSE, kernel_close)
            m_u8 = cv2.GaussianBlur(m_u8, (5, 5), 0)
            proc.stdin.write(m_u8.tobytes())

            idx += 1
            if idx % 300 == 0:
                print(f"Processed {idx}/{total} frames ({idx/(time.time()-t0):.1f} fps)")

    cap.release()
    proc.stdin.close()
    proc.wait()
    print(f"Done: {idx} frames in {time.time()-t0:.1f}s -> {args.output_matte}")


if __name__ == "__main__":
    main()
