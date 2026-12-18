import os

for path, _, filenames in os.walk("."):
    for file in filenames:

        fullname = os.path.join(path, file)

        if fullname.endswith(".html"):
            contents = ""
            with open(fullname, "r", encoding="UTF-8") as f:
                contents = f.read()
                contents = contents.replace("&mdash;", "—")
                contents = contents.replace("&rsquo;", "’")
                contents = contents.replace("&rdquo;", "”")
                contents = contents.replace("&ldquo;", "“")
                contents = contents.replace("<p>", " ")
                contents = contents.replace("</p>", "")
                contents = contents.replace("\n", "")

                for i in range(0, 10):
                    contents = contents.replace("  ", " ")

            with open(fullname, "w", encoding="UTF-8") as f:
                f.write(contents)
