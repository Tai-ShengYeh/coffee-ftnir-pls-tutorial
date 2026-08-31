import io
import re

file_path = r'D:\opencode\coffee_fntir_pls_tutorial\FTNIR_咖啡水分PLS迴歸教學網.html'
with io.open(file_path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. We will find the nav block
nav_start = text.find('<nav class="space-y-1 text-sm font-medium">')
nav_end = text.find('</nav>', nav_start)
if nav_start == -1 or nav_end == -1:
    print("Nav not found")
    exit()

nav_content = text[nav_start:nav_end]

# 2. We will find each <a> tag and its number
# e.g., <span>2. 近紅外光譜...
def replace_nav_number(m):
    # m.group(1) is the number
    num = int(m.group(1))
    if num >= 2:
        return f"<span>{num+1}."
    return m.group(0)

# Replace existing numbers >= 2 with num+1
nav_content = re.sub(r'<span>(\d+)\.', replace_nav_number, nav_content)

# 3. Create the new nav item for Chapter 2
new_nav_item = """
                    <a href="#msi-nir-application" class="flex items-center space-x-2.5 px-3 py-2 rounded-xl text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 hover:text-coffee-800 dark:hover:text-amber-300 transition-colors">
                        <i data-lucide="activity" class="w-4 h-4 text-emerald-500"></i>
                        <span>2. 水分吸附等溫線 (MSI) 與 NIR</span>
                    </a>"""

# Insert new nav item after item 1
# Item 1 is '<a href="#overview"...</a>'
idx_item1_end = nav_content.find('</a>') + 4
nav_content = nav_content[:idx_item1_end] + new_nav_item + nav_content[idx_item1_end:]

# 4. Create the new nav item for Chapter 12 (References)
ref_nav_item = """
                    <a href="#references" class="flex items-center space-x-2.5 px-3 py-2 rounded-xl text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 hover:text-coffee-800 dark:hover:text-amber-300 transition-colors">
                        <i data-lucide="book-open" class="w-4 h-4 text-indigo-500"></i>
                        <span>12. 延伸閱讀與參考文獻</span>
                    </a>"""

nav_content = nav_content + ref_nav_item

# 5. Replace nav block
new_text = text[:nav_start] + nav_content + text[nav_end:]

with io.open(file_path, 'w', encoding='utf-8') as f:
    f.write(new_text)

print("Navigation updated successfully.")
