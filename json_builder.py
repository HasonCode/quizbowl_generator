import google.generativeai as genai
import colorama

# genai.configure(api_key = "AIzaSyD_Los3SUtvUDen4KzZxMzWCWWESkoMqfM")
# file = genai.upload_file("visual_art/art1.png")
# model = genai.GenerativeModel("models/gemini-1.5-flash")

# chat = model.generate_content([file,"\n\n","""Generate json contents for the uploaded image
#                               split into title, type, creator, date, and frequency."""])
# print(chat.text)


def content_uploader(folder:str,file_stem:str,num_files:str,export_file:str,start_page = 1):
    jsoner = open(f"{export_file}.json","w")
    genai.configure(api_key="AIzaSyD_Los3SUtvUDen4KzZxMzWCWWESkoMqfM")
    model = genai.GenerativeModel(model_name="models/gemini-1.5-flash")
    for i in range(start_page,num_files+1):
        try:
            file = genai.upload_file(f"{folder}/{file_stem}{i}.png")
            chat = model.generate_content([file,"\n\n","""Generate json contents for the uploaded image
                                split into title, type, creator, date, and frequency."""])
            jsoner.write(chat.text)
        except:
            print(colorama.Fore.RED + f"{i} failed attempt ❌")
        finally:
            print(colorama.Fore.GREEN + f"{i} happened ✅")

# def other_content_uploader(folder:str,file_stem:str,page_numbers:list[int],export_file):
#     jsoner = open(f"{export_file}.json","w")
#     genai.

content_uploader("literature","lit",10,"literature_list2",10)
    
#ART
"""1 happened
2 happened
3 failed attempt
3 happened
4 happened
5 happened
6 happened
7 happened
8 happened
9 failed attempt
9 happened
10 happened
11 failed attempt
11 happened
12 happened
13 happened
14 happened
15 failed attempt
15 happened
16 happened
17 happened
18 happened
19 happened
20 failed attempt
20 happened
21 failed attempt
21 happened
22 happened
"""

#Notable People
"""1 happened ✅
2 happened ✅
3 happened ✅
4 happened ✅
5 happened ✅
6 happened ✅
7 happened ✅
8 happened ✅
9 happened ✅
10 happened ✅
11 happened ✅
12 happened ✅
13 happened ✅
14 happened ✅
15 happened ✅
16 happened ✅
17 happened ✅
18 happened ✅
19 happened ✅
20 happened ✅
21 happened ✅
22 happened ✅
23 happened ✅
24 happened ✅
25 failed attempt ❌
25 happened ✅
26 failed attempt ❌
26 happened ✅"""

#Music
"""
1 happened ✅
2 happened ✅
3 happened ✅
4 happened ✅
5 happened ✅
6 happened ✅
7 happened ✅
8 failed attempt ❌
8 happened ✅
9 failed attempt ❌
9 happened ✅
10 happened ✅
11 happened ✅
12 happened ✅
13 happened ✅
14 happened ✅
15 happened ✅
16 happened ✅
17 happened ✅
18 happened ✅
19 happened ✅
20 happened ✅
21 happened ✅
22 happened ✅
23 happened ✅
24 happened ✅
25 happened ✅
26 failed attempt ❌
26 happened ✅
27 happened ✅
28 happened ✅
29 happened ✅
30 happened ✅
31 happened ✅
32 happened ✅
33 happened ✅
34 happened ✅
35 happened ✅
36 happened ✅
37 happened ✅
38 happened ✅
39 happened ✅
40 happened ✅
41 happened ✅
42 happened ✅
"""

#Military History
"""
1 happened ✅
2 happened ✅
3 happened ✅
4 happened ✅
5 happened ✅
6 happened ✅
7 happened ✅
8 failed attempt ❌
8 happened ✅
9 failed attempt ❌
9 happened ✅
10 failed attempt ❌
10 happened ✅
11 happened ✅
12 happened ✅
13 happened ✅
14 happened ✅
15 happened ✅
16 happened ✅
17 happened ✅
18 happened ✅
19 happened ✅
20 happened ✅
21 happened ✅
22 happened ✅
23 happened ✅
24 happened ✅
25 happened ✅
26 happened ✅
27 happened ✅
28 happened ✅
"""
#literature
"""
1 happened ✅
2 happened ✅
3 happened ✅
4 happened ✅
5 happened ✅
6 happened ✅
7 happened ✅
8 happened ✅
9 happened ✅
10 failed attempt ❌
10 happened ✅
11 happened ✅
12 failed attempt ❌
12 happened ✅
13 happened ✅
14 happened ✅
15 happened ✅
16 happened ✅
17 happened ✅
18 happened ✅
19 happened ✅
20 happened ✅
21 happened ✅
22 happened ✅
23 happened ✅
24 happened ✅
25 happened ✅
26 happened ✅
27 happened ✅
28 happened ✅
29 happened ✅
30 happened ✅
31 happened ✅
32 failed attempt ❌
32 happened ✅
33 happened ✅
34 happened ✅
35 happened ✅
36 happened ✅
37 happened ✅
38 happened ✅
39 failed attempt ❌
39 happened ✅
40 happened ✅
41 happened ✅
42 happened ✅
43 happened ✅
44 happened ✅
45 happened ✅
46 happened ✅
47 happened ✅
48 happened ✅
49 happened ✅
50 happened ✅
51 happened ✅
52 happened ✅
53 happened ✅
54 happened ✅
55 happened ✅
56 happened ✅
57 happened ✅
58 happened ✅
59 happened ✅
60 happened ✅
61 happened ✅
62 happened ✅
63 happened ✅
64 happened ✅
65 happened ✅
66 happened ✅
67 happened ✅
68 happened ✅
69 happened ✅
70 happened ✅
71 happened ✅
72 happened ✅"""