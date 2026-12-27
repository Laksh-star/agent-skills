from voice import *
T={'1':"In summer, I was the most loved thing in the house.",'2':"Then, at nine, the power went.",'3':"They took the mats, the pillows, and the stories.",'4':"I heard them through the ceiling, laughing.",'5':"Grandmother did my job, by hand.",'6':"At four o'clock, I came back.",'7':"Nobody came down."}
for k,t in T.items(): print(k,round(say(t,f'v/{k}.wav',33,.88),2),t)
for i,(s,t) in enumerate(((32,'Ha ha ha! No, no, he fell in the well! Ha ha ha!'),(31,'And then what? Tell it again, tell it again.'),(33,'Ha ha! That is not how it went at all.'),(3,'Move over. That is my pillow. Ha ha.'))): say(t,f'v/m{i}.wav',s,1.1)
