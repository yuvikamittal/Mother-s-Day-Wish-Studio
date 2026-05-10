from tkinter import *
from tkinter import ttk 
from PIL import Image, ImageTk
import os
import sys
import subprocess
from wishes import GenerateWishes
from collage import CollageMaker
from video_generator import VideoMaker

class MothersDayWishStudio:

    def open_wishes_window(self):
        self.new_window = Toplevel(self.root)
        self.app = GenerateWishes(self.new_window)

    def open_collage_window(self):
        subprocess.Popen([sys.executable, "collage.py"])

    def open_video_window(self):
        subprocess.Popen([sys.executable, "video_generator.py"])    
  

    def open_surprise_window(self):
        subprocess.Popen([sys.executable, "surprise.py"])              

    def __init__(self, root):
        self.root = root
        self.root.title("Mother's Day Wish Studio")
        self.root.geometry("1530x790+0+0")
        self.root.config(bg="pink")


        

        #background image
        img1=Image.open(r"C:\Users\HP\Desktop\images\mothersday.jpg")
        img1=img1.resize((1530,710),Image.Resampling.LANCZOS)
        self.photoimg1=ImageTk.PhotoImage(img1)

        self.bg_img=Label(self.root,image=self.photoimg1)
        self.bg_img.place(x=0,y=80,width=1530,height=710)

        #top image
        img2=Image.open(r"C:\Users\HP\Desktop\images\pink heart.avif")
        img2=img2.resize((1530,80),Image.Resampling.LANCZOS)
        self.photoimg2=ImageTk.PhotoImage(img2)

        self.top_img=Label(self.root,image=self.photoimg2)
        self.top_img.place(x=0,y=0,width=1530,height=80)

        #heading
        self.heading = Label(self.root, text="Mother's Day Wish Studio", font=("times new roman", 30, "bold"), bg="pink", fg="red")
        self.heading.pack(pady=20)

        #Wishes button
        img3=Image.open(r"C:\Users\HP\Desktop\images\wishes.avif")
        img3=img3.resize((220,200),Image.Resampling.LANCZOS)
        self.photoimg3=ImageTk.PhotoImage(img3)

        b1=Button(self.bg_img,image=self.photoimg3,cursor="hand2",command=self.open_wishes_window)
        b1.place(x=630,y=60,width=220,height=180)

        b1_1=Button(self.bg_img,text="Generate Wishes",cursor="hand2",font=("times new roman",15,"bold"),bg="deeppink",fg="white",command=self.open_wishes_window)
        b1_1.place(x=630,y=238,width=220,height=30)

        #Make Collage button
        img4=Image.open(r"C:\Users\HP\Desktop\images\collage.jpg")
        img4=img4.resize((220,200),Image.Resampling.LANCZOS)
        self.photoimg4=ImageTk.PhotoImage(img4)

        b2=Button(self.bg_img,image=self.photoimg4,cursor="hand2",command=self.open_collage_window)
        b2.place(x=890,y=60,width=220,height=180)

        b2_1=Button(self.bg_img,text="Generate Collage",cursor="hand2",font=("times new roman",15,"bold"),bg="deeppink",fg="white",command=self.open_collage_window)
        b2_1.place(x=890,y=238,width=220,height=30)


        #Video button
        img5=Image.open(r"C:\Users\HP\Desktop\images\video.jpg")
        img5=img5.resize((220,200),Image.Resampling.LANCZOS)
        self.photoimg5=ImageTk.PhotoImage(img5)

        b3=Button(self.bg_img,image=self.photoimg5,cursor="hand2",command=self.open_video_window)
        b3.place(x=630,y=320,width=220,height=180)

        b3_1=Button(self.bg_img,text="Generate Video",cursor="hand2",font=("times new roman",15,"bold"),bg="deeppink",fg="white",command=self.open_video_window)
        b3_1.place(x=630,y=498,width=220,height=30)

        #Surprise Ideas
        img6=Image.open(r"C:\Users\HP\Desktop\images\surprise.webp")
        img6=img6.resize((220,200),Image.Resampling.LANCZOS)
        self.photoimg6=ImageTk.PhotoImage(img6) 

        b4=Button(self.bg_img,image=self.photoimg6,cursor="hand2",command=self.open_surprise_window)
        b4.place(x=890,y=320,width=220,height=180)

        b4_1=Button(self.bg_img,text="Surprise Ideas",cursor="hand2",font=("times new roman",15,"bold"),bg="deeppink",fg="white",command=self.open_surprise_window)
        b4_1.place(x=890,y=498,width=220,height=30)

        #side label
        side_label = Label(self.bg_img,text="M\nA\nD\nE\n \nW\nI\nT\nH\n \nL\nO\nV\nE\n      ❤️",font=("times new roman", 22, "bold"),bg="pink",fg="white")
        side_label.place(x=1190, y=60, width=60, height=500)



root = Tk()
app = MothersDayWishStudio(root)
root.mainloop()