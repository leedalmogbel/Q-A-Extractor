accepted condition 
-the PDF metadata must be accessible so that libraries can open the file stream.
-The algorithm must recognize character encodings (UTF-8). This means the PDF must be "digitally created" (e.g., exported from Word, PowerPoint, etc.)
-Ensures there is enough "body of text" to create reviewer and quiz questions
-The algorithm looks for full sentences (subject-verb-object) rather than just symbols, numbers, or fragmented code snippets.

rejected condition
-If the PDF consists mostly of diagrams, infographics, or screenshots without accompanying captions, there isn't enough textual data for the algorithm to summarize.
-If the PDF contains only bullet points without explanations (e.g., "1. Java, 2. PHP, 3. C++") and lacks transitional verbs like "is a..." or "refers to...", no "Question-Answer" pairs can be formed.
-If the PDF is full of math formulas, source code (symbols like { } [ ] ; ), or messy data, the algorithm cannot distinguish which part is the "Term" and which is the "Definition."