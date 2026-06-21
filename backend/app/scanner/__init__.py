from app.scanner.python_scanner import PythonScanner
from app.scanner.js_scanner import JSScanner
from app.scanner.generic_scanner import GenericScanner
from app.scanner.registry import register

register("python", PythonScanner())
register("javascript", JSScanner())
register("typescript", JSScanner())
register("text", GenericScanner())
