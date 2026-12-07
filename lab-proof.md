# Lab Proof: Prompt Engineering Lab

## 1. Goal and artifact changed
My goal was to make the AI give the same kind of answer every time. I worked on three tasks: sentiment of a customer message, a product description, and pulling facts out of order feedback. The artifact I changed is the prompts in `prompt-engineering.ipynb`. I changed one thing at a time and ran each prompt 15 times.

## 2. One input, one run, and evidence
Input: the product description task. I asked for a wireless mouse at $29.99 and ran the same prompt 15 times. With my first loose prompt, the answers were very different. They were between 252 and 354 words long, and the titles came back in different styles. The first baseline is saved in `runs_15_v1.json`. Then I added a clear format: a short title, a description of 50 to 60 words, and exactly 3 bullet points. That gave 11 correct answers out of 15. Then I added two examples of a finished description. That gave 12 out of 15.

## 3. Final output
The sentiment prompt went from answers that varied from run to run to the same label in 15 out of 15 runs. The order feedback prompt gave a correct, complete answer in 15 out of 15 runs, with only 2 different wordings. The product description went from very long answers to about 70 to 85 words in total, in the right format, in 12 out of 15 runs. Two things did not help. Examples for the sentiment task gave no gain. Asking the AI to think step by step for the order feedback did not make it more correct. It made the wording less consistent: 11 different answers instead of 2.

## 4. Failure, limit, or open question
My prompts worked best on the one example I tuned them on. On three new products the product prompt dropped to 1 out of 5, 2 out of 5 and 4 out of 5 correct. The description length went from 45 to 68 words, so the AI does not count words well. On a new order message the AI left the order number empty even though #55512 was in the text. One answer also pasted the order number into the delivery comment. When a message was both good and bad, the AI invented a label that I never allowed ("mixed"). I did not fix these in this lab. I also saw that the AI added facts I never gave it, like "long battery life". My open question is how to stop it from adding facts that are not in the request.

## 5. One reusable rule
Test every prompt on new inputs before you trust it. A prompt that works on one example can fail on the next one. Also look at the failed answers before you blame the prompt. My first step by step run looked bad (8 out of 15), but the problem was how I read the answers, not the prompt.