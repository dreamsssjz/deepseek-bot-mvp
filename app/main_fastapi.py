import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import json
import uuid
import os
from engine.executor import TaskExecutor
from fastapi import Body

app = FastAPI(title="DeepSeek Bot API")

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.post("/run_task")
def run_task(config: dict = Body(...)):
    """
    直接接收 JSON 对象并立即执行
    """
    try:
        # 把 dict 先写到临时文件，再交给 TaskExecutor
        tmp_file = UPLOAD_DIR / f"{uuid.uuid4()}.json"
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        executor = TaskExecutor(str(tmp_file))
        executor.run()
        return {"status": "success", "task_id": config.get("name")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload_config")
async def upload_config(file: UploadFile = File(...)):
    """
    上传 JSON 配置文件并保存
    """
    if file.content_type != "application/json":
        raise HTTPException(status_code=400, detail="仅支持 JSON 文件")
    cid = str(uuid.uuid4())
    save_path = UPLOAD_DIR / f"{cid}.json"
    with open(save_path, "wb") as f:
        f.write(await file.read())
    return {"config_id": cid, "path": str(save_path)}

@app.get("/logs/{task_name}")
def get_logs(task_name: str):
    """
    下载对应任务日志
    """
    log_path = Path("logs") / f"{task_name}.log"
    if not log_path.exists():
        raise HTTPException(status_code=404, detail="日志不存在")
    return FileResponse(log_path, media_type="text/plain")

@app.get("/outputs/{task_name}/{filename}")
def get_screenshot(task_name: str, filename: str):
    """
    下载截图
    """
    f = Path("outputs") / task_name / filename
    if not f.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    return FileResponse(f)

@app.post("/run_file")
def run_file(config_id: str):
    """根据 config_id 执行 uploads 目录下对应的 JSON 文件"""
    file_path = UPLOAD_DIR / f"{config_id}.json"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="配置文件不存在")
    try:
        executor = TaskExecutor(str(file_path))
        executor.run()
        return {"status": "success", "task_id": file_path.stem}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("app.main_fastapi:app", host="0.0.0.0", port=8000, reload=True)