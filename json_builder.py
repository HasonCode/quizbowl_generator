from google import genai
import colorama
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_api_key() -> str:
    api_key = os.environ.get("GOOGLE_API_KEY")
    if api_key:
        return api_key

    api_key_file = ROOT / "api_key.txt"
    if api_key_file.exists():
        return api_key_file.read_text().strip()

    raise EnvironmentError("Set GOOGLE_API_KEY or create api_key.txt before calling Gemini.")


def content_uploader(folder: str, file_stem: str, num_files: int, export_file: str, start_page: int = 1):
    client = genai.Client(api_key=load_api_key())
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash-lite")
    prompt = """Generate json contents for the uploaded image
split into title, type, creator, date, and frequency."""

    with open(f"{export_file}.json", "w") as jsoner:
        for i in range(start_page, num_files + 1):
            try:
                uploaded_file = client.files.upload(file=f"{folder}/{file_stem}{i}.png")
                response = client.models.generate_content(
                    model=model_name,
                    contents=[uploaded_file, "\n\n", prompt],
                )
                jsoner.write(response.text or "")
            except Exception as exc:
                print(colorama.Fore.RED + f"{i} failed attempt ❌: {exc}")
            finally:
                print(colorama.Fore.GREEN + f"{i} happened ✅")

# def other_content_uploader(folder:str,file_stem:str,page_numbers:list[int],export_file):
#     jsoner = open(f"{export_file}.json","w")
#     genai.

if __name__ == "__main__":
    content_uploader("literature", "lit", 10, "literature_list2", 10)
    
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