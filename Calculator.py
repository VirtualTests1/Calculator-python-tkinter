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
        
        for i in range(4):
            self.columnconfigure(i, weight=1)
        for i in range(6):
            self.rowconfigure(i, weight=1)

    def createScreen(self):
        self.screenValue = StringVar()
        self.screenValue.set("")
        self.screen = Entry(self, textvariable=self.screenValue,
                            font="lucida 50 bold", justify=RIGHT, state=DISABLED)
        self.screen.grid(row=0, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")

    def createFrame(self):
        f = Frame(self, background=self.bgColor)
        return f

    def showError(self, title, message):
        self.screenValue.set(message)
        self.screen.update()

    def calculate(self, event):
        widget = event.widget
        if hasattr(widget, 'cget'):
            exp = widget.cget("text").strip()
        else:
            exp = widget
        
        if exp == 'C':
            self.screenValue.set("")
        elif exp == '=':
            self.evaluateExpression()
        else:
            self.screenValue.set(self.screenValue.get() + exp)
        self.screen.update()

    def evaluateExpression(self):
        try:
            expression = self.screenValue.get()
            if not expression:
                return
            
            getcontext().prec = 20
            
            result = self.safeEval(expression)
            self.screenValue.set(result)
        except ZeroDivisionError:
            self.showError("错误", "除数不能为零！")
        except SyntaxError:
            self.showError("错误", "表达式格式错误！")
        except NameError:
            self.showError("错误", "表达式包含无效字符！")
        except Exception as e:
            self.showError("错误", f"计算出错：{str(e)}")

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
        elif key in ['plus', 'KP_Add']:
            self.screenValue.set(self.screenValue.get() + '+')
        elif key in ['minus', 'KP_Subtract']:
            self.screenValue.set(self.screenValue.get() + '-')
        elif key in ['asterisk', 'KP_Multiply']:
            self.screenValue.set(self.screenValue.get() + '*')
        elif key in ['slash', 'KP_Divide']:
            self.screenValue.set(self.screenValue.get() + '/')
        elif key == 'period':
            self.screenValue.set(self.screenValue.get() + '.')
        elif key in ['Return', 'KP_Enter']:
            self.evaluateExpression()
        elif key == 'Escape':
            self.screenValue.set("")
        elif key == 'BackSpace':
            current = self.screenValue.get()
            if current:
                self.screenValue.set(current[:-1])
        self.screen.update()

    def createButton(self, frame, buttonValue, row, col):
        b = Button(frame, text=buttonValue, font="lucida 40 bold",
                   bg=self.bgColor, fg="white")
        b.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        b.bind('<Button-1>', self.calculate)
        return b


if __name__ == '__main__':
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
