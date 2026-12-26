# CBIO+ MCH Care Group Flipcharts

Tablet flipcharts for the CBIO+ mother and child health Care Group lessons: two introductory lessons for Care Group Volunteers (A and B) and 17 monthly group lessons, from early pregnancy to the child's second birthday.

**Status:** Draft, December 2026. Needs clinical review. Not yet pre-tested. Do not use with Neighbor Groups. Text in square brackets marks what must be adapted or reviewed for the project area.

- `index.html`: list of lessons.
- `lesson-*.html`: one self-contained flipchart per lesson, with the full 90-minute lesson plan on the text side of the cover. Pictures, fonts and script are embedded, so each file works offline once opened.
- `review/`: every picture with its caption, for checking. `review/cast.jpg` is the reference sheet used to keep the characters the same.
- `source/`: the lesson text (`lessons-a-to-8.txt`, `lessons-9-to-17.txt`) and the scripts that build the flipcharts from it.

Pictures: 30 are from the CBIO+ MCH Register and 126 were drawn for these lessons in December 2026 with an AI image model (ElevenLabs, Gemini Nano Banana 2.1). The lesson format follows the CBIO+ CMD flipcharts.

**Offline use.** `sw.js` stores the index and all lessons on the tablet the first time any page of this site is opened with a connection. If a lesson file is added or renamed, add it to the list in `sw.js` and raise `VERSION`.
