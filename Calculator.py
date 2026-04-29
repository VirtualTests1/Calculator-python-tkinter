from tkinter import *
from tkinter import messagebox
from decimal import Decimal, getcontext


class Window(Tk):
    def __init__(self, size, title, mode):
        super().__init__()
        self.geometry(size)
        self.title(title)
        self.bgColor = mode
        self.config(background=mode)
        self.attributes('-alpha', 0.8)
        
        self.minsize(width=400, height=600)
        
        self.defaultFontSize = 50
        self.errorFontSize = 24
        self.currentFontSize = self.defaultFontSize
        
        for i in range(4):
            self.columnconfigure(i, weight=1)
        for i in range(6):
            self.rowconfigure(i, weight=1)

    def createScreen(self):
        self.screenValue = StringVar()
        self.screenValue.set("")
        
        self.screenFont = font.Font(family="lucida", size=self.defaultFontSize, weight="bold")
        
        self.screen = Label(self, textvariable=self.screenValue,
                            font=self.screenFont, justify=RIGHT, anchor="e",
                            bg="white", fg="black", padx=10, pady=10)
        self.screen.grid(row=0, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")
        
        self.screen.bind("<Configure>", self.onScreenResize)

    def onScreenResize(self, event):
        self.adjustFontSize()

    def adjustFontSize(self):
        try:
            screen_width = self.screen.winfo_width()
            if screen_width < 100:
                return
            
            current_text = self.screenValue.get()
            if not current_text:
                if self.currentFontSize != self.defaultFontSize:
                    self.currentFontSize = self.defaultFontSize
                    self.screenFont.configure(size=self.currentFontSize)
                    self.screen.configure(wraplength=0, justify=RIGHT)
                return
            
            text_length = len(current_text)
            is_error = "错误" in current_text or "除数" in current_text or "格式" in current_text or "无效" in current_text
            
            if is_error:
                max_font_size = self.errorFontSize
                ideal_width = screen_width - 40
                
                test_font = font.Font(family="lucida", size=max_font_size, weight="bold")
                text_width = test_font.measure(current_text)
                
                if text_width > ideal_width and len(current_text) > 10:
                    wraplength = ideal_width
                    lines = self.countLines(current_text, test_font, wraplength)
                    
                    if lines > 2:
                        for size in range(max_font_size, 12, -2):
                            test_font.configure(size=size)
                            lines = self.countLines(current_text, test_font, wraplength)
                            if lines <= 3:
                                max_font_size = size
                                break
                    
                    self.currentFontSize = max_font_size
                    self.screenFont.configure(size=self.currentFontSize)
                    self.screen.configure(wraplength=wraplength, justify=LEFT)
                else:
                    self.currentFontSize = max_font_size
                    self.screenFont.configure(size=self.currentFontSize)
                    self.screen.configure(wraplength=0, justify=CENTER)
            else:
                if text_length <= 8:
                    target_size = self.defaultFontSize
                elif text_length <= 12:
                    target_size = 40
                elif text_length <= 16:
                    target_size = 32
                elif text_length <= 20:
                    target_size = 26
                else:
                    target_size = 20
                
                if self.currentFontSize != target_size:
                    self.currentFontSize = target_size
                    self.screenFont.configure(size=self.currentFontSize)
                    self.screen.configure(wraplength=0, justify=RIGHT)
        except:
            pass

    def countLines(self, text, test_font, wraplength):
        lines = 1
        current_line_width = 0
        
        for char in text:
            char_width = test_font.measure(char)
            if current_line_width + char_width > wraplength:
                lines += 1
                current_line_width = char_width
            else:
                current_line_width += char_width
        
        return lines

    def createFrame(self):
        f = Frame(self, background=self.bgColor)
        return f

    def showError(self, title, message):
        self.screenValue.set(message)
        self.after(100, self.adjustFontSize)
        self.screen.update()

    def calculate(self, event):
        widget = event.widget
        if hasattr(widget, 'cget'):
            exp = widget.cget("text").strip()
        else:
            exp = widget
        
        if exp == 'C':
            self.screenValue.set("")
            self.after(100, self.adjustFontSize)
        elif exp == '=':
            self.evaluateExpression()
        else:
            self.screenValue.set(self.screenValue.get() + exp)
            self.after(100, self.adjustFontSize)
        self.screen.update()

    def evaluateExpression(self):
        try:
            expression = self.screenValue.get()
            if not expression:
                return
            
            getcontext().prec = 20
            
            result = self.safeEval(expression)
            self.screenValue.set(result)
            self.after(100, self.adjustFontSize)
        except ZeroDivisionError:
            self.showError("错误", "错误：除数不能为零！")
        except SyntaxError:
            self.showError("错误", "错误：表达式格式错误！请检查输入。")
        except NameError:
            self.showError("错误", "错误：表达式包含无效字符！")
        except Exception as e:
            self.showError("错误", f"错误：计算出错 - {str(e)}")

    def safeEval(self, expression):
        expression = expression.replace(' ', '')
        
        tokens = self.tokenize(expression)
        
        result = None
        currentOperator = None
        
        for token in tokens:
            if token in ['+', '-', '*', '/']:
                currentOperator = token
            else:
                try:
                    num = Decimal(token)
                    if result is None:
                        result = num
                    else:
                        if currentOperator == '+':
                            result = result + num
                        elif currentOperator == '-':
                            result = result - num
                        elif currentOperator == '*':
                            result = result * num
                        elif currentOperator == '/':
                            if num == 0:
                                raise ZeroDivisionError
                            result = result / num
                except:
                    raise SyntaxError
        
        if result is None:
            raise SyntaxError
        
        if result == result.to_integral_value():
            return int(result)
        else:
            return float(result.normalize())

    def tokenize(self, expression):
        tokens = []
        currentNumber = ''
        
        for char in expression:
            if char.isdigit() or char == '.':
                currentNumber += char
            elif char in ['+', '-', '*', '/']:
                if currentNumber:
                    tokens.append(currentNumber)
                    currentNumber = ''
                tokens.append(char)
            else:
                raise SyntaxError
        
        if currentNumber:
            tokens.append(currentNumber)
        
        return tokens

    def keyPress(self, event):
        key = event.keysym
        
        if key in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']:
            self.screenValue.set(self.screenValue.get() + key)
            self.after(100, self.adjustFontSize)
        elif key in ['plus', 'KP_Add']:
            self.screenValue.set(self.screenValue.get() + '+')
            self.after(100, self.adjustFontSize)
        elif key in ['minus', 'KP_Subtract']:
            self.screenValue.set(self.screenValue.get() + '-')
            self.after(100, self.adjustFontSize)
        elif key in ['asterisk', 'KP_Multiply']:
            self.screenValue.set(self.screenValue.get() + '*')
            self.after(100, self.adjustFontSize)
        elif key in ['slash', 'KP_Divide']:
            self.screenValue.set(self.screenValue.get() + '/')
            self.after(100, self.adjustFontSize)
        elif key == 'period':
            self.screenValue.set(self.screenValue.get() + '.')
            self.after(100, self.adjustFontSize)
        elif key in ['Return', 'KP_Enter']:
            self.evaluateExpression()
        elif key == 'Escape':
            self.screenValue.set("")
            self.after(100, self.adjustFontSize)
        elif key == 'BackSpace':
            current = self.screenValue.get()
            if current:
                self.screenValue.set(current[:-1])
                self.after(100, self.adjustFontSize)
        self.screen.update()

    def createButton(self, frame, buttonValue, row, col):
        b = Button(frame, text=buttonValue, font="lucida 40 bold",
                   bg=self.bgColor, fg="white")
        b.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        b.bind('<Button-1>', self.calculate)
        return b


if __name__ == '__main__':
    from tkinter import font as tkfont
    font = tkfont
    
    calculator = Window("475x710", "Calculator by Ritwick", "black")
    
    for i in range(4):
        calculator.columnconfigure(i, weight=1)
    for i in range(6):
        calculator.rowconfigure(i, weight=1)
    
    calculator.createScreen()
    
    mainFrame = Frame(calculator, background=calculator.bgColor)
    mainFrame.grid(row=1, column=0, rowspan=5, columnspan=4, sticky="nsew")
    
    for i in range(4):
        mainFrame.columnconfigure(i, weight=1)
    for i in range(5):
        mainFrame.rowconfigure(i, weight=1)
    
    calculator.createButton(mainFrame, "7", 0, 0)
    calculator.createButton(mainFrame, "8", 0, 1)
    calculator.createButton(mainFrame, "9", 0, 2)
    calculator.createButton(mainFrame, "C", 0, 3)
    
    calculator.createButton(mainFrame, "4", 1, 0)
    calculator.createButton(mainFrame, "5", 1, 1)
    calculator.createButton(mainFrame, "6", 1, 2)
    calculator.createButton(mainFrame, "+", 1, 3)
    
    calculator.createButton(mainFrame, "1", 2, 0)
    calculator.createButton(mainFrame, "2", 2, 1)
    calculator.createButton(mainFrame, "3", 2, 2)
    calculator.createButton(mainFrame, "*", 2, 3)
    
    calculator.createButton(mainFrame, "0", 3, 0)
    calculator.createButton(mainFrame, ".", 3, 1)
    calculator.createButton(mainFrame, "/", 3, 2)
    calculator.createButton(mainFrame, "-", 3, 3)
    
    equalsButton = Button(mainFrame, text="=", font="lucida 40 bold",
               bg="black", fg="white")
    equalsButton.grid(row=4, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")
    equalsButton.bind('<Button-1>', calculator.calculate)
    
    calculator.bind('<Key>', calculator.keyPress)
    calculator.focus_set()
    
    calculator.mainloop()
