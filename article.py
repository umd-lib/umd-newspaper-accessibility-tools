class Article:
    def __init__(self, title = "", subtitle="", authors = "", orderedParagraphs = []):
        self.title = title
        self.subtitle = subtitle
        self.authors = authors
        self.orderedParagraphs = orderedParagraphs

    def __str__(self):
        return "Title: " + self.title + "\nSubtitle: " + self.subtitle + "\nAuthor(s): " + self.authors + "\nParagraphs: \n\t" + "\n\t".join(self.orderedParagraphs) + "\n\n"

    # -> Str fileName
    def write(self):
        if self.title == "":
            print("Error: article has no title")
            print(self)
        else:
            with open(self.title + ".txt", "w", encoding="UTF-8") as f:
                f.write(f"Title: {self.title}\n")
                f.write(f"Subtitle: {self.subtitle}\n")
                f.write(f"Author(s): {self.authors}\n")
                f.write(f"Paragraphs:\n")

                for each in self.orderedParagraphs:
                    f.write(f"\t{each}\n")

        return self.title + ".txt"