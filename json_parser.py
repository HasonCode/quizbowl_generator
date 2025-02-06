import json
import random
from typing import Union
from google import generativeai as genai
file_dict = {
"art_file" : open("art_list.json","r"),
"lit_file" : open("literature_list.json","r"),
"mil_file" : open("military_list.json","r"),
"mus_file" : open("music_list.json","r"),
"pop_file" : open("people_list.json","r"),
}
json_dict = {
    "art_json" : json.load(file_dict["art_file"]),
    "lit_json" : json.load(file_dict["lit_file"]),
    "mil_json" : json.load(file_dict["mil_file"]),
    "mus_json" : json.load(file_dict["mus_file"]),
    "pop_json" : json.load(file_dict["pop_file"])
}
len_dict = {
    "art_len":714,
    "lit_len":3293,
    "mil_len":1095,
    "mus_len":1634,
    "pop_len":845
}
weighting_dict = {}
weights_arr = []
for k in len_dict:
    weight_arr = []
    for i in range(k):
        for j in range(k-i):
            weight_arr.append(i)
        weights_arr.append(weight_arr)
weighting_dict = {
    "art_weights" : weights_arr[0],
    "lit_weights" : weights_arr[1],
    "mil_weights" : weights_arr[2],
    "mus_weights" : weights_arr[3],
    "pop_weights" : weights_arr[4]

}

# print(random.choice(art))
def topic_chooser(topic_stem):
    return json_dict[random.choice(weighting_dict[topic_stem+"_weights"])]


#TODO: MAKE FUNCTION TO GENERATE BASED ON RANDOMLY CHOSEN TOPIC
#THEN START WORKING ON APP GUI
def chatfunc(topic:str = "starry night", additional_info:list = []):
    question_list = []
    info_string  = ""
    info_string = "".join(str(i) for i in additional_info)
    genai.configure(api_key = "AIzaSyD_Los3SUtvUDen4KzZxMzWCWWESkoMqfM")
    model = genai.GenerativeModel(model_name = "gemini-1.5-flash-002")
    for i in range(1):
        response = model.generate_content(["""Please generate a question for the following topic beginning with 
                                           a stem like "These [insert vague description]" or "This [vague description] person" and starting with lesser 
                                           known information before gradually declining in difficulty. These questions
                                           should then end with the statement "For 10 points" followed by the most
                                           revealing information about the question. Designate at some point where 
                                           more revealing information is given the cutoff for a power and insert [[power]]
                                           into the output string at that point. In a separate section beginning with [[citation]],
                                           include citations for where the information was drawn from - any websites or reputable sources for the information. Finally, try to 
                                           keep the question length between 45 and 120 words. In a final portion of the response
                                           add the answer and/or all intended answers marked by [[answer]]
                                           ""","\n",topic,info_string])
        question_list.append(response.text)
    return question_list[0]
# item = random.choice(json_dict["art_json"])
# print(chatfunc(item["Title"],[item["Type"],item["Creator"],item["Date"]]))