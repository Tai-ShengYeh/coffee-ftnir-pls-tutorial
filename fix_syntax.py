import json

file_path = r"D:\opencode\coffee_fntir_pls_tutorial\FTNIR_咖啡水分PLS迴歸教學網.html"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

bad_snippet = """                        ticks: {
                            callback: function(value, index, values) {
                                const label = nmLabels[index];
                                return label.split(' ')[0]; // 僅顯示數字，完整資訊留在 tooltip
                            }
                        }
                    },
                        grid: { color: 'rgba(156, 163, 175, 0.15)' }
                    },"""

good_snippet = """                        ticks: {
                            callback: function(value, index, values) {
                                const label = nmLabels[index];
                                return label.split(' ')[0]; // 僅顯示數字，完整資訊留在 tooltip
                            }
                        }
                    },"""

if bad_snippet in content:
    content = content.replace(bad_snippet, good_snippet)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("Syntax error fixed successfully.")
else:
    print("Snippet not found. Let's dump the surroundings.")
    idx = content.find("callback: function")
    if idx != -1:
        print(content[idx:idx+300])
    else:
        print("Not found at all")
