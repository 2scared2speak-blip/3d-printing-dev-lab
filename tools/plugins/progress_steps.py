"""Example plugin: say something at every 10 percent."""
_last = {"step": None}


def on_reading(status):
    if status["progress"] is None:
        return
    step = int(status["progress"] // 10) * 10
    if step != _last["step"]:
        _last["step"] = step
        print(f"{status['file']}: passed {step} %")


def on_print_complete(text, status):
    print("Done:", text)
