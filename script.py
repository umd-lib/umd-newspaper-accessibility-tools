import xml.etree.ElementTree as ET
import article
from time import time
from bs4 import BeautifulSoup as bs
from bs4 import Tag

timeStart = time()

# STATIC VARIABLES

ISSUE_DIR = "2015012601/"
OCR_DIR = "2015012601/"
METS_DIR = "2015012601_article-level/"
METS_FILE_NAME = ISSUE_DIR + METS_DIR + "2015012601.xml"


# BEGIN HELPER FUNCTIONS

# given a .txt filename, this function converts it to a standardized HTML format for newspaper articles
# Str fileName ->
def txtToHTML(fileName):
    with open(fileName, "r", encoding="UTF-8") as txt:
        template = bs(open("./templates/article-template.html"), "html.parser")

        reachedParas = False
        paras = []
        for each in txt.readlines():
            if reachedParas:
                paras.append(each.strip())

            elif each.startswith("Title"):
                articleTitle = ", ".join(each.split(": ")[1:])
            elif each.startswith("Subtitle"):                
                subtitle = ", ".join(each.split(": ")[1:])
            elif each.startswith("Author(s)"):
                authors = ", ".join(each.split(": ")[1:])
            elif each.startswith("Paragraphs"):
                reachedParas = True

    # fill data for masthead
    template.find(id="article-name").string = f"{articleTitle}: {subtitle}"
    template.find(id="publication-name").string = "PUBLICATION NAME PLACEHOLDER" # easiest implementation would be to derive from full issue's metadata
    template.find(id="volume-issue-nums").string = "VOLUME, ISSUE NUM PLACEHOLDER" # easiest implementation would be to derive from full issue's metadata
    template.find(id="article-date").string = "DATE PLACEHOLDER" # easiest implementation would be to derive from full issue's metadata
    template.find(id="byline").string = authors
    template.find(id="full-issue-link").string = "ISSUE URL PLACEHOLDER" # easiest implementation would be to derive from full issue's metadata

    # fill paragraphs
    paragraphNodes = []
    mainContent = template.find(id="content")
    paraPlaceholder = template.find("p")

    for each in paras:
        tempPara = Tag(name="p")
        tempPara.string = each
        paragraphNodes.append(tempPara)

    for each in paragraphNodes:
        template.body.append(each)

    template.find("p").extract()

    with open(fileName.split(".txt")[0] + ".html", "w", encoding="UTF-8") as out:
        out.write(template.prettify())


                

# given a list of OCR file names and a list of text block XML IDs, outputs the combined's human-readable text
# assumes length of both lists is the same
# [OCR file name (str)] -> [XML ID (str)] -> paragraph text (str)
def findText(ocrFile, blockID, title=None):
    if len(ocrFile) == 0:
        return ""

    words = []
    i = 0
    while i < len(ocrFile):
        with open(ocrFile[i], "r", encoding="UTF-8") as f:
            blockTree = ET.parse(f, parser=ET.XMLParser(encoding="UTF-8"))
            blockRoot = blockTree.getroot()
            block = blockRoot.find(f".//*[@ID='{blockID[i]}']")

            # if statement was originally used to exclude "see team, page x", etc. but I need to find a better pattern since this condition isn't fully accurate
            # if "STYLEREFS" not in block.attrib or "PAR_RIGHT" not in block.attrib["STYLEREFS"]:
            wordNodes = block.findall(f".//*[@CONTENT]")

            for each in wordNodes:
                # discard second half of hyphenated word (full word is stored in all hyphenated parts)
                if 'SUBS_TYPE' in each.attrib and each.attrib['SUBS_TYPE'] == "HypPart2":
                    continue
                # discard hyphens within hyphenated words
                elif each.tag == "{http://www.loc.gov/standards/alto/ns-v2#}HYP":
                    continue
                # extract hyphenated word
                elif 'SUBS_CONTENT' in each.attrib:
                    words.append(each.attrib['SUBS_CONTENT'])
                # extract word
                else:
                    words.append(each.attrib['CONTENT'])


        i += 1

    # discard text if it appears to be a jump reference
    if ("from" in [word.lower() for word in words] and "page" in [word.lower() for word in words]) or (("see" in [word.lower() for word in words] or "continued" in [word.lower() for word in words]) and ("page" in [word.lower() for word in words] or "p." in [word.lower() for word in words])):
        if len(words) < 7:
            return ""

    return " ".join(words)

    

# BEGIN SCRIPT

tree = ET.parse(METS_FILE_NAME)
root = tree.getroot()

# in the XML, ocr files are referred to as ocrFile1, ocrFile2, etc.
# these codeblocks match these nicknames with their respective file names
ocrFiles = {}
for each in root.iter():
    if each.tag.endswith("fileSec"):
        ocrNode = each
for each in ocrNode.findall('.//*[@ID]'):
    if each.attrib['ID'].startswith("ocrFile"):
        key = each.attrib['ID']
    else:
        continue

    subNode = each.find('.//*[@{http://www.w3.org/1999/xlink}href]')
    value = subNode.attrib['{http://www.w3.org/1999/xlink}href']

    ocrFiles[key] = value


# generate a list of all top-level article nodes
logicalStructure = []
for child in root:
    if "TYPE" in child.attrib and child.attrib["TYPE"] == "LOGICAL":
        logicalStructure.append(child)
logicalStructure = logicalStructure[0]
articleNodes = []
articleRoot = logicalStructure.findall(".//*[@TYPE='content']")[0]
for descendant in articleRoot.iter():
    if "TYPE" in descendant.attrib and descendant.attrib["TYPE"] == "article" and "LABEL" in descendant.attrib:
        articleNodes.append(descendant)


# turn list of article nodes into list of article objects
# extract title, subtitle, author(s), and paragraphs from article nodes and use them to create article objects
articles = []
for art in articleNodes:
    title = ""
    subheading = ""
    authors = ""
    paras = []

    # title
    files = []
    blocks = []
    for node in art.iter():
        if "TYPE" in node.attrib and node.attrib["TYPE"] == "title":
            for subNode in node.iter():
                if "FILEID" in subNode.attrib and "BEGIN" in subNode.attrib:
                    files.append(ISSUE_DIR + OCR_DIR + ocrFiles[subNode.attrib["FILEID"]])
                    blocks.append(subNode.attrib["BEGIN"])
    title = findText(files, blocks)

    # subtitle
    files = []
    blocks = []
    for node in art.iter():
            if "TYPE" in node.attrib and node.attrib["TYPE"] == "subheadline":
                for subNode in node.iter():
                    if "FILEID" in subNode.attrib and "BEGIN" in subNode.attrib:
                        files.append(ISSUE_DIR + OCR_DIR + ocrFiles[subNode.attrib["FILEID"]])
                        blocks.append(subNode.attrib["BEGIN"])
    subheading = findText(files, blocks)

    # author(s)
    files = []
    blocks = []
    for node in art.iter():
            if "TYPE" in node.attrib and node.attrib["TYPE"] == "author":
                for subNode in node.iter():
                    if "FILEID" in subNode.attrib and "BEGIN" in subNode.attrib:
                        files.append(ISSUE_DIR + OCR_DIR + ocrFiles[subNode.attrib["FILEID"]])
                        blocks.append(subNode.attrib["BEGIN"])
    authors = findText(files, blocks)


    # paragraphs
    files = []
    blocks = []
    parasNodes = []
    for node in art.iter():
        if "TYPE" in node.attrib and node.attrib["TYPE"] == "paragraph":
            parasNodes.append(node)
    for para in parasNodes:
        files = []
        blocks = []
        for subNode in para.iter():
            if "FILEID" in subNode.attrib and "BEGIN" in subNode.attrib:
                files.append(ISSUE_DIR + OCR_DIR + ocrFiles[subNode.attrib["FILEID"]])
                blocks.append(subNode.attrib["BEGIN"])

        paras.append(findText(files, blocks, title))


    while "" in paras:
        paras.remove("")
    curr = article.Article(title, subheading, authors, paras)
    articles.append(curr)

for each in articles:
    txtToHTML(each.write())

print(f"Total time: {time() - timeStart} seconds")