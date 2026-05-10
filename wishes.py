from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk
import random

class GenerateWishes:

    def __init__(self, root):
        self.root = root
        self.root.title("Mother's Day Wishes")
        self.root.geometry("1530x790+0+0")


        #BACKGROUND IMAGE 
        img1 = Image.open(r"C:\Users\HP\Desktop\images\pinterest.jpg")
        img1 = img1.resize((1370, 700), Image.Resampling.LANCZOS)

        self.photoimg1 = ImageTk.PhotoImage(img1)

        self.bg_img = Label(self.root, image=self.photoimg1)
        self.bg_img.place(x=0, y=0, width=1370, height=700)


        #HEADING 
        self.heading = Label(
            self.root,
            text="💖 Special Wishes For Mom 💖",
            font=("Georgia", 28, "bold"),
            bg="#fff0f5",
            fg="#cc0066"
        )

        self.heading.place(x=490, y=50)


        #WISH LABEL
        self.wish_label = Label(
            self.root,
            text="Click below to generate heartfelt wishes ❤️",
            font=("Comic Sans MS", 18, "bold"),
            bg="#fff0f5",
            fg="#99004d",
            wraplength=550,
            justify=CENTER,
            padx=25,
            pady=25
        )

        self.wish_label.place(x=440, y=220, width=650, height=220)


        #WISHES LIST
        self.wishes = [

"""Mom, thank you for always being my biggest supporter, my safe place,
and my strongest inspiration. Your love makes every moment of life
beautiful and meaningful. Happy Mother’s Day ❤️""",

"""No matter how difficult life becomes, your hugs always make everything
feel better. Thank you for filling my world with love, care, and happiness.
You are truly the heart of our family 🌸""",

"""Mom, your sacrifices, patience, and unconditional love can never be
replaced by anyone. I feel lucky every single day to have a mother like you.
Happy Mother’s Day 💖""",

"""Everything good that I have learned in life comes from you.
Your kindness, strength, and love inspire me every day.
Thank you for being the best mom in the world ✨""",

"""A mother’s love is the purest form of magic. Thank you for always
believing in me, encouraging me, and standing beside me in every situation.
I love you Mom 🌷"""
        ]

        #BUTTON
        generate_btn = Button(
            self.root,
            text="Generate Wishes 💌",
            command=self.show_wish,
            font=("times new roman", 18, "bold"),
            bg="#ff4d88",
            fg="white",
            activebackground="#ff1a66",
            activeforeground="white",
            cursor="hand2",
            bd=0
        )

        generate_btn.place(x=620, y=480, width=260, height=50)

    #WISH GENERATION FUNCTION
    def show_wish(self):
        random_wish = random.choice(self.wishes)
        self.wish_label.config(text="")
        def typing_effect(index=0):
            if index <= len(random_wish):
                self.wish_label.config(
                    text=random_wish[:index]
                )
                self.root.after(30, typing_effect, index + 1)
        typing_effect()


#MAIN
if __name__ == "__main__":

    root = Tk()
    app = GenerateWishes(root)
    root.mainloop()