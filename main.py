import json, os, re
from kivy.app import App
from kivy.core.window import Window 
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button 
from kivy.uix.label import Label 
from kivy.uix.scrollview import ScrollView
from kivy.utils import get_color_from_hex as hx, escape_markup

BG, CARD, BLUE, LBLUE, YEL = '14181F', '1F2630', '3776AB', '5B9BD5', 'FFD43B'
TXT, DIM, GRN, RED = 'E6EDF3', '8B949E', '3FB950', 'F85149'
Window.clearcolor = hx(BG)

# (title, explanation, code, output, question, options, answer index)
LESSONS = [
    ("print()", "print() shows something on the screen. Text goes inside quotes. Numbers and maths work without quotes.",
     'print("Hello, world!")\nprint(2 + 3)', "Hello, world!\n5",
     "Which line prints Hi?", ['print("Hi")', 'Print("Hi")', 'echo "Hi"'], 0),
    ("Variables", "A variable is a name that holds a value. Use = to store it. You can change it any time.",
     "score = 10\nscore = score + 5\nprint(score)", "15",
     "x = 4, then x = x * 2. What is x?", ["4", "8", "6"], 1),
    ("Strings", "Text is called a string. An f-string puts variables inside text using curly braces. Strings have handy methods.",
     'name = "Ada"\nprint(f"Hi {name}!")\nprint(name.upper())\nprint(len(name))', "Hi Ada!\nADA\n3",
     'What does len("code") give?', ["3", "4", "5"], 1),
    ("Numbers", "Python is a calculator. // divides and drops the decimals, % gives the remainder, ** is power.",
     "print(7 // 2)\nprint(7 % 2)\nprint(2 ** 3)\nprint(7 / 2)", "3\n1\n8\n3.5",
     "What is 10 % 3?", ["1", "3", "0"], 0),
    ("If / else", "if runs code only when a condition is True. else runs when it is False. Indentation matters!",
     'temp = 30\nif temp > 25:\n    print("Hot")\nelse:\n    print("Cool")', "Hot",
     "Which keyword runs when the if condition is False?", ["then", "else", "otherwise"], 1),
    ("Loops", "A for loop repeats code. range(3) makes the numbers 0, 1 and 2. A while loop repeats until its condition is False.",
     "for i in range(3):\n    print(i)", "0\n1\n2",
     "What numbers does range(3) give?", ["1, 2, 3", "0, 1, 2", "0, 1, 2, 3"], 1),
    ("Lists", "A list holds many values in order. Counting starts at 0. append() adds to the end.",
     'fruits = ["apple", "mango"]\nfruits.append("kiwi")\nprint(fruits[0])\nprint(len(fruits))', "apple\n3",
     "What is the index of the first item?", ["0", "1", "-1"], 0),
    ("Functions", "A function is reusable code. Define it with def, give it inputs, and send back a result with return.",
     'def greet(name):\n    return "Hi " + name\nprint(greet("Sam"))', "Hi Sam",
     "Which keyword defines a function?", ["func", "function", "def"], 2),
]
 
PAT = re.compile(r'(#.*)|("[^"\n]*"|\'[^\'\n]*\')|\b(def|if|else|elif|for|in|while|True|False)\b'
                 r'|\b(print|range|len|upper|append)\b|(\b\d+(?:\.\d+)?\b)')
COLS = [DIM, 'A5E075', YEL, '7EB6E8', 'F78C6C']


def hl(code):
    out, pos = [], 0
    for m in PAT.finditer(code):
        out.append(escape_markup(code[pos:m.start()]))
        g = next(i for i in range(1, 6) if m.group(i))
        out.append('[color=%s]%s[/color]' % (COLS[g - 1], escape_markup(m.group())))
        pos = m.end()
    out.append(escape_markup(code[pos:]))
    return ''.join(out)
    
    
def lab(text, size=15, color=TXT, mono=False, **kw):
    a = dict(halign='left', valign='top', size_hint_y=None)
    a.update(kw)
    l = Label(text=text, markup=True, font_size=sp(size), color=hx(color),
              font_name='RobotoMono-Regular' if mono else 'Roboto', **a)
    l.bind(width=lambda i, w: setattr(i, 'text_size', (w, None)),
           texture_size=lambda i, s: setattr(i, 'height', s[1]))
    return l
    
    
class Card(BoxLayout):
    def __init__(self, color=CARD, **kw):
        super().__init__(orientation='vertical', size_hint_y=None, padding=dp(14), spacing=dp(8), **kw)
        with self.canvas.before:
            Color(*hx(color))
            self.r = RoundedRectangle(radius=[dp(12)])
        self.bind(pos=self._u, size=self._u, minimum_height=self.setter('height'))
        
    def  _u(self, *a):
        self.r.pos, self.r.size = self.pos, self.size 
        
        
class PyLearn(App):
    def build(self):
        self.title = 'PyLearn'
        self.f = os.path.join(self.user_data_dir, 'done.json')
        try:
            with open(self.f) as fh:
                self.done = set(json.load(fh))
        except Exception:
            self.done = set()
        self.box = BoxLayout()
        Window.bind(on_keyboard=self.on_key)
        self.home()
        return self.box
        
    def on_key(self, w, key, *a):
        if key == 27 and self.inlesson:
            self.home()
            return True
            
    def show(self, view):
        self.box.clear_widgets()
        self.box.add_widget(view)
        
    def btn(self, text, color, cb, h=52, w=None):
        b = Button(text=text, background_normal='', background_color=hx(color), color=hx(TXT),
                   font_size=sp(16), size_hint_y=None, height=dp(h))
        if w:
            b.size_hint_x, b.width = None, dp(w)
        b.bind(on_release=cb)
        return b
        
    def scroll(self, items):
        sv = ScrollView()
        inner = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(12))
        inner.bind(minimum_height=inner.setter('height'))
        for w in items:
            inner.add_widget(w)
        sv.add_widget(inner)
        return sv
        
    def home(self, *a):
        self.inlesson = False 
        col = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        col.add_widget(lab('[b][color=%s]Py[/color][color=%s]thon[/color][/b] basics' % (LBLUE, YEL), 36))
        col.add_widget(lab('>>> %d / %d lessons done' % (len(self.done), len(LESSONS)), 14, DIM, True))
        items = []
        for i, L in enumerate(LESSONS):
            ok = i in self.done
            b = self.btn('%02d    %s%s' % (i + 1, L[0], '  (done)' if ok else ''), CARD, lambda w, i=i: self.lesson(i), 60)
            b.color, b.halign, b.valign, b.padding_x = hx(GRN if ok else TXT), 'left', 'middle', dp(18)
            b.bind(size=lambda w, s: setattr(w, 'text_size', s))
            items.append(b)
        col.add_widget(self.scroll(items))
        self.show(col)
        
    def lesson(self, i):
        self.inlesson = True
        t, text, code, out, q, opts, ans = LESSONS[i]
        root = BoxLayout(orientation='vertical', padding=dp(14), spacing=dp(10))
        top = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(12))
        top.add_widget(self.btn('<', CARD, self.home, 48, 52))
        top.add_widget(lab('[b]%s[/b]' % escape_markup(t), 24, YEL, size_hint_y=1, valign='middle'))
        root.add_widget(top)
        
        cc = Card()
        cc.add_widget(lab('>>> code', 12, DIM, True))
        cc.add_widget(lab(hl(code), 16, mono=True))
        oc = Card('0D1117')
        oc.add_widget(lab('output', 12, DIM, True))
        oc.add_widget(lab(escape_markup(out), 16, GRN, True))
        qc = Card()
        qc.add_widget(lab('[b]Quick check[/b]', 14, LBLUE))
        qc.add_widget(lab(escape_markup(q), 17))
        fb = lab('', 15)
        
        def pick(k, b):
            if i in self.done:
                return
            if k == ans:
                b.background_color = hx(GRN)
                fb.text, fb.color = 'Correct!', hx(GRN)
                self.done.add(i)
                with open(self.f, 'w') as fh:
                    json.dump(sorted(self.done), fh)
            else:
                b.background_color = hx(RED)
                fb.text, fb.color = 'Not quite. Try again.', hx(RED)
                
        for k, o in enumerate(opts):
            qc.add_widget(self.btn(o, '2B3441', lambda b, k=k: pick(k, b), 48))
        qc.add_widget(fb)
        last = i + 1 >= len(LESSONS)
        nxt = self.btn('All lessons' if last else 'Next lesson >', BLUE,
                       self.home if last else (lambda *a: self.lesson(i + 1)))
        root.add_widget(self.scroll([lab(escape_markup(text), 16), cc, oc, qc, nxt]))
        self.show(root)
        
        
PyLearn().run()

