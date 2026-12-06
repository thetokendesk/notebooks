# Speed on a 24 GB card: the prompts

## A 1,000-word answer

Sent as a raw completion (no chat template), greedy (temperature 0), exactly 1,300 tokens written (`ignore_eos`), at an 8K context:

````text
Write a 1,000-word magazine article explaining how a lighthouse works, from the lamp and the lens to the keepers who once ran them.
````

## After a long fill

The context filled with llama.cpp's own source files, cut to fit the context, then this question, then exactly 512 tokens written:

````text
// ===== end of files =====

Question: In plain English, what is the code above for? Answer in a few sentences.
Answer:
````
