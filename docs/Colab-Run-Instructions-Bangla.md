# Pneumonia Detection — Google Colab Run Instructions (Bangla)

Notebook: `Pneumonia_Detection_Research.ipynb` — ChatGPT-এর 27-cell pipeline (Custom CNN 30 epoch, MobileNetV2 15+8, EfficientNetB0 15+8), T4 GPU, শেষে Google Drive backup।

## কীভাবে চালাবে

1. [Google Colab](https://colab.research.google.com) খোলো → **File → Upload notebook** → `Pneumonia_Detection_Research.ipynb` upload করো।
2. **Runtime → Change runtime type → T4 GPU** select করে Save করো। (GPU না নিলে Cell 1 assert error দেবে — এটা ইচ্ছা করেই রাখা।)
3. **Cell 1–8** একে একে চালাও (dataset download ~1.24 GB + audit)। Download-এ কয়েক মিনিট লাগতে পারে।
4. Audit output নিচের expected output-এর সাথে মেলাও। মিললে **Cell 9–27** চালাও। না মিললে থামো, output পাঠাও।
5. Training চলাকালে tab বন্ধ কোরো না। শেষ হলে **Cell 27** চালিয়ে Google Drive-এ backup নাও (`MyDrive/Pneumonia_Research/outputs/`)। Session disconnect হলে `/content` মুছে যায়, তাই Cell 27 অবশ্যই চালাবে।
6. Cell 23-এর **FINAL MODEL COMPARISON** table আর Cell 24-এর efficiency table-এর screenshot/output পাঠাও — তাহলে result analysis করে দেব।

## Expected audit output (sandbox CPU-তে আগেই যাচাই করা)

```
ZIP size: 1235.51 MB
Dataset directories: .DS_Store, test, train     <- val folder নেই, এটা স্বাভাবিক
train NORMAL 1349, PNEUMONIA 3883
val   NORMAL 0,    PNEUMONIA 0
test  NORMAL 234,  PNEUMONIA 390
Total images: 5856
Class distribution: NORMAL 1583, PNEUMONIA 4273
Valid images: 5856, Corrupted images: 0
Unique image hashes: 5824, Duplicate groups: 30, cross-split duplicates: 0
Image modes: L 5573, RGB 283
```

খেয়াল করো: Mendeley v2 ZIP-এ আলাদা `val` folder নেই (Kaggle mirror-এ val 8/8 থাকে, train 1341/3875)। Notebook Cell 9-এ train থেকে stratified 85:15 train/validation split বানায়, original test (624) untouched থাকে।

## সমস্যা হলে

- **GPU assert error:** Runtime-এ T4 select করা হয়নি, অথবা GPU quota শেষ। কিছুক্ষণ পরে আবার চেষ্টা করো।
- **Download fail:** Cell 2 আবার চালাও। তাতেও না হলে Mendeley page (DOI 10.17632/rscbjbr9sj.2) থেকে ZIP download করে Colab-এর `/content/pneumonia_project/raw/`-এ upload করে Cell 2 আবার চালাও (ZIP থাকলে download skip হবে)।
- **Session disconnect / runtime crash:** আবার Cell 1 থেকে চালাতে হবে; Drive-এ backup থাকলে model ফিরে পাওয়া যাবে।
- **কোনো cell-এ error:** পুরো error message-টা copy করে পাঠাও, fix করে দেব। নিজে code বদলিও না — তাহলে তিন model-এর comparison fair থাকবে না।

## মনে রাখো

- এটা research prototype, clinical diagnosis নয়। Dataset pediatric (1–5 বছর), adult X-ray-তে performance একই নাও হতে পারে।
- Test set দিয়ে threshold/model tuning করা যাবে না — notebook-এ threshold validation set থেকেই select হয় (target recall 95%)।
- Dataset citation: Kermany et al. (2018), Mendeley Data v2, https://doi.org/10.17632/rscbjbr9sj.2 (CC BY 4.0)
