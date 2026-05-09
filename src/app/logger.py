import json
import logging
from datetime import datetime,timezone

#把普通日志变成JSON风格输出
# logging.Formatter 是 Python 官方提供的日志格式化器基类，相当于传进来一个普通日志
class JsonFormatter(logging.Formatter):
    # 这里的 record 是什么？
    # 当你写：logger.info("request completed")
    # Python logging 内部会自动创建一个对象，叫 LogRecord。
    # 这个 LogRecord 里面保存了这条日志的全部信息，比如：
    # 日志级别，logger 名字，日志消息，文件名，行号，异常信息，extra 里的自定义字段
    def format(self,record: logging.LogRecord)->str:
        payload = {
            "timestamp" : datetime.now(timezone.utc).isoformat(),
            "level" : record.levelname,
            "logger" : record.name,
            "message" : record.getMessage(),
        }
        for field in (
            "event",
            "request_id",
            "error_code",
            "retryable",
            "method",
            "path",
            "status_code",
            "duration_ms",
        ):
            # 看看当前这条日志有没有这些额外字段，如果有，就加到最终 JSON 里。
            #if hasattr 检查record这个对象身上有没有field这个属性
            if hasattr(record,field):
                #把record上对应字段的值塞进payload字典里
                #比如：如果 field == "event"，就相当于 record.event
                # 如果 field == "request_id"，就相当于 record.request_id
                #  payload[field] = ...
                #  相当于：payload["event"] = record.event
                #        payload["request_id"] = record.request_id#
                payload[field] = getattr(record,field)
        #如果这条日志带有异常信息就进入这里
        if record.exc_info:
            #self.formatException(。。。）把异常信息格式化成字符串
            payload["exception"] = self.formatException(record.exc_info)
        #json.dumps(。。。）把python字典转成JSON字符串
        #ensure_ascii=False 让中文正常显示，而不是变成Unicode转译
        return json.dumps(payload,ensure_ascii=False)

# 统一拿logger，创建并且返回一个配置好的logger
def get_logger(name:str = "app")->logging.Logger:
    logger = logging.getLogger(name)
    #如果这个logger已经配过handler了，就直接返回
    if logger.handlers:
        return logger
    #设置日志级别
    logger.setLevel(logging.INFO)
    #创建handler
    # logging.StreamHandler() 是一个输出处理器，可以理解为，把日志输出到终端/控制台
    handler = logging.StreamHandler()
    #这个handler输出日志时，使用JsonFormatter
    handler.setFormatter(JsonFormatter())
    # 把 handler 加到 logger 上
    logger.addHandler(handler)
    #不要把这条日志再向上穿给上层logger，防止日志重复输出
    logger.propagate = False
    return logger
