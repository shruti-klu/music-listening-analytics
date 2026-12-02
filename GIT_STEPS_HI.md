# Git par upload (GitHub)

Pehle GitHub par **new empty repository** banayein. Repository ka naam, example: `music-listening-analytics-analysis`. GitHub par README ya license add na karein, kyunki project folder mein files pehle se hain.

VS Code mein `data-analysis-assignment` folder kholkar Terminal mein ye commands ek-ek karke chalayein. `YOUR-USERNAME` ko apne GitHub username se badlein aur URL mein apne repo ka exact naam rakhein.

```powershell
git init
git add .
git status
git commit -m "Add music listening analysis project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/music-listening-analytics-analysis.git
git push -u origin main
```

`git status` files ki list dikhata hai; `git push` ke baad GitHub repo refresh karke files dekhein. GitHub login maange to apne browser/app se sign in karein.

Agar `remote origin already exists` aaye, ye chalayein:

```powershell
git remote set-url origin https://github.com/YOUR-USERNAME/music-listening-analytics-analysis.git
git push -u origin main
```

Git install na ho to pehle Git for Windows install karein. Kisi ko share karne ke liye GitHub repo ka link bhej sakte hain; repo public ho to wo dekh sakte hain.
