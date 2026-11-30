import io,os,subprocess
import pymupdf
SOFFICE = r'C:/Program Files\LibreOffice\program\soffice.exe'
TITLES=[]
for f in ('part1.md','part2.md','part3.md','part4.md'):
    for line in io.open(f,encoding='utf-8'):
        if line.startswith('## '): TITLES.append(line[3:].strip())
        elif line.startswith('### '): TITLES.append(line[4:].strip())

def build(): subprocess.run(['python','build_docx.py'],check=True,stdout=subprocess.DEVNULL)
def topdf():
    if os.path.exists('《天窗智巡》技术报告.pdf'): os.remove('《天窗智巡》技术报告.pdf')
    subprocess.run([SOFFICE,'--headless','--convert-to','pdf','--outdir','.','《天窗智巡》技术报告.docx'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def scan():
    d=pymupdf.open('《天窗智巡》技术报告.pdf'); res={}
    for t in TITLES:
        for i in range(2,d.page_count):
            if t in d[i].get_text(): res[t]=i-1; break
    return res,d.page_count

build(); topdf()
pages,n=scan()
io.open('_toc.txt','w',encoding='utf-8').write(''.join('%s\t%d\n'%(t,pages[t]) for t in TITLES if t in pages))
build(); topdf()
pages2,n2=scan()
print('pages',n,'->',n2,'stable',pages==pages2)
print('missing',[t for t in TITLES if t not in pages2])
for t in TITLES:
    print(pages2.get(t),t)
