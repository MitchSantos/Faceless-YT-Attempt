"""Nightmare Minutes EP111, decision video: a very tall tailor stands by the beds of sick people. No gore, nobody dies in the pictures or in the words, and everybody in this film gets better.
Rule for the pictures: PERIWINKLE BLUE is only ever the coats he brings."""



EP = dict(
    slug="atyourfeet", gap=0.55,
    say=[
        dict(id="a1", text="If he stands at your head, you'll be fine. ... If he stands at your feet, he's brought your coat.", pre=0.30, post=0.50, marks={"head1": "head", "fine1": "fine", "feet1": "feet", "coat1": "coat"}),
        dict(id="b1", text="He's my godfather. He's a tailor. He's very tall, and he's never late. ... But he's missed every single one of my birthdays.", post=0.45,
             marks={"god1": "godfather", "tailor1": "tailor", "tall1": "tall", "late1": "late", "birth1": "birthdays"}),
        dict(id="b2", text="And nobody can see him but me.", post=0.50, marks={"see1": "see"}),
        dict(id="o1", text="When somebody's sick, he stands by the bed. At the head, and they get better. ... At the feet, and they put on the coat. And they go with him.", post=0.60,
             marks={"sick1": "sick", "better1": "better", "feet2": "feet", "puton1": "put", "go1": "go"}),
        dict(id="p1", text="Last winter, my piano teacher got sick. ... And he was at her feet.", post=0.45, marks={"piano1": "piano", "feet3": "feet"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I hid the coat. ... He wasn't even angry. He'd brought another one. ... It was my size.", pre=0.1, post=0.45, marks={"hid1": "hid", "angry1": "angry", "another1": "another", "size1": "size"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I turned the bed around. ... And now, he was at her head.", post=0.40, marks={"turned1": "turned", "around1": "around", "head2": "head"}),
        dict(id="e2", text="She sat up, and asked for soup.", post=0.50, marks={"sat1": "sat", "soup1": "soup"}),
        dict(id="e3", text="My godfather looked at me for a very long time. And then he said,", post=0.35, marks={"looked1": "looked", "said1": "said"}),
        dict(id="v1", voice="tail111", text="Once.", post=0.90, marks={"once1": "Once"}),
        dict(id="f1", gain=1.4, text="And then I got sick. ... And I woke up, and he was at my feet. ... It was a very small coat.", post=0.50, marks={"got2x": "got", "woke1": "woke", "feet4": "feet", "small1": "small"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So I turned around. ... And so did he.", pre=0.1, post=0.55, marks={"turned2": "turned", "did1": "did"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="g1", text="So I said, you owe me nine birthday presents. ... I only want one. Could you wait, until I finish my story?", post=0.45,
             marks={"owe1": "owe", "nine1": "nine", "one1": "one", "wait1": "wait", "story1": "story"}),
        dict(id="v2", voice="tail111", text="Of course.", post=0.45, marks={"course1": "course"}),
        dict(id="g2", text="And he sat down. ... I don't think anybody had ever told him one before.", post=0.55, marks={"sat2": "sat", "told1": "told"}),
        dict(id="h1", text="So I told him about my godfather. He's a tailor. He's very tall, and he's never late. ... And by the morning, I felt fine. But I wasn't finished.", post=0.45,
             marks={"told2": "told", "tall2": "tall", "morning1": "morning", "fine2": "fine", "finished1": "finished"}),
        dict(id="h2", text="I'm still not finished. He's had to make the coat bigger. ... Three times.", post=0.55, marks={"still1": "still", "bigger1": "bigger", "three1": "Three"}),
        dict(id="i1", voice="old111", text="I was nine, back then. ... I'm ninety-three.", post=0.55, marks={"nine2": "nine", "ninety1": "ninety-three"}),
        dict(id="i2", voice="old111", text="He says it's the best story he's ever heard. And he can't wait to find out how it ends. ... It ends like this.", post=0.10,
             marks={"best1": "best", "cant1": "can't", "ends1": "ends", "this1": "this"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
