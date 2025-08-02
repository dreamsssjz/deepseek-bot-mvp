import sys
from engine.executor import TaskExecutor

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("用法: python main.py config/example_config.json")
        sys.exit(1)
    executor = TaskExecutor(sys.argv[1])
    executor.run()