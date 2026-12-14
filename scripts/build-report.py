from pathlib import Path
import json
from zipfile import ZipFile
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'report'
SHOTS = REPORT / 'screenshots'
ASSETS = REPORT / 'template-assets'
SHOTS.mkdir(parents=True, exist_ok=True)

def font(size, mono=False):
    candidates = ([r'C:\Windows\Fonts\consola.ttf', r'C:\Windows\Fonts\lucon.ttf'] if mono else
                  [r'C:\Windows\Fonts\times.ttf', r'C:\Windows\Fonts\arial.ttf'])
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()

def code_capture():
    path=SHOTS/'week7demo-validation-source.png'
    if not path.exists():
        raise FileNotFoundError(f'Missing Week 7 demo source screenshot: {path}')
    return path

def schema_capture():
    path=SHOTS/'week7demo-database-source.png'
    if not path.exists():
        raise FileNotFoundError(f'Missing Week 7 demo database screenshot: {path}')
    return path

def output_capture():
    source=SHOTS/'week7demo-post-create.png'
    if not source.exists():
        raise FileNotFoundError(f'Missing Postman screenshot: {source}')
    with Image.open(source) as screenshot:
        # Focus the figure on the request URL, POST body, 201 status, and saved task.
        path=SHOTS/'postman-create-task-cropped.png'
        screenshot.crop((390,130,1285,850)).save(path)
    return path

def add_page_field(paragraph):
    run=paragraph.add_run()
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); run._r.addnext(fld)

def add_toc_line(doc, label, page):
    p=doc.add_paragraph(style='Normal')
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.78),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
    p.add_run(label); p.add_run('\t'+str(page))
    return p

def add_heading(doc, text, level=1):
    p=doc.add_paragraph(style='Heading 1' if level==1 else 'Heading 2')
    p.paragraph_format.keep_with_next=True
    p.add_run(text)
    return p

def add_caption(doc, text, note):
    p=doc.add_paragraph(style='Normal'); p.paragraph_format.keep_with_next=True
    p.paragraph_format.space_before=Pt(3)
    r=p.add_run(text); r.bold=True
    n=doc.add_paragraph(style='Normal'); n.paragraph_format.left_indent=Inches(.5); n.paragraph_format.first_line_indent=Inches(-.5)
    label=n.add_run('Note. '); label.italic=True; n.add_run(note)

def extract_demo_images():
    """Save every screenshot embedded in the supplied Week 7 demo document."""
    source=ROOT.parent/'Week7demo.docx'
    if not source.exists():
        raise FileNotFoundError(f'Missing Week 7 demo document: {source}')
    paths=[]
    with ZipFile(source) as archive:
        for number in range(1,14):
            member=f'word/media/image{number}.png'
            path=SHOTS/f'week7demo-image-{number:02d}.png'
            path.write_bytes(archive.read(member))
            paths.append(path)
    return paths

demo_images=extract_demo_images()
doc=Document()
section=doc.sections[0]
section.page_width=Inches(8.5); section.page_height=Inches(11)
section.top_margin=Inches(.5); section.bottom_margin=Inches(.5); section.left_margin=Inches(.65); section.right_margin=Inches(.65)
section.header_distance=Inches(.5); section.footer_distance=Inches(.5)

normal=doc.styles['Normal']; normal.font.name='Times New Roman'; normal.font.size=Pt(10)
normal._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
normal.paragraph_format.line_spacing=1.0; normal.paragraph_format.space_after=Pt(2)
for name,size in [('Heading 1',11),('Heading 2',11)]:
    style=doc.styles[name]; style.font.name='Times New Roman'; style.font.size=Pt(size); style.font.bold=True; style.font.color.rgb=RGBColor(0,0,0)
    style._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
    style.paragraph_format.line_spacing=1.0; style.paragraph_format.space_before=Pt(3); style.paragraph_format.space_after=Pt(1)
doc.styles['Caption'].font.name='Times New Roman'; doc.styles['Caption'].font.size=Pt(10)

# The reference places the page field in the top-right header, including on the cover.
header=section.header.paragraphs[0]; header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
header.paragraph_format.line_spacing=1.0; header.add_run(''); add_page_field(header)

# Page 1: cover modeled on the supplied IAU cover page.
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(62); p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0
logo=ASSETS/'image1.png'
if logo.exists(): p.add_run().add_picture(str(logo),width=Inches(1.05))
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(92); p.paragraph_format.line_spacing=2.0
r=p.add_run('Collaborative To-Do List REST API'); r.bold=True
for text in ['Sameer Thakuri','International American University (IAU)','CSE 230: Web Design and Development','Professor Subin Chitrakar','December 11, 2026']:
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.line_spacing=2.0; p.add_run(text)
doc.add_page_break()

# Page 2: compact contents and figures indexes, combined to preserve the 6-page assignment limit.
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True; p.add_run('Table of Contents').bold=True
for label,page in [('Collaborative To-Do List REST API',3),('Introduction',3),('Project scope and tools',3),('Implementation: model and persistence',3),('Implementation: routes and validation',4),('Source evidence and operational notes',5),('Results and evaluation',5),('Operational considerations',6),('Conclusion',6),('Appendix A: Week 7 demo screenshots (13 images)',7),('References',20)]: add_toc_line(doc,label,page)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(10); p.paragraph_format.keep_with_next=True; p.add_run('Table of Figures').bold=True
add_toc_line(doc,'Figures 1–13. Complete screenshot set with individual notes',7)
doc.add_page_break()

# Page 3: introduction, scope, data model.
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True
p.add_run('Collaborative To-Do List REST API').bold=True
add_heading(doc,'Introduction')
doc.add_paragraph('This project implements the backend REST API for a collaborative to-do list. API clients can create tasks, retrieve all tasks or one task, filter by completion, update task fields, and delete records. Resource-based paths and standard HTTP methods make the task collection available to clients such as Postman. Frontend development is outside the scope of this submission and can be completed later.')
doc.add_paragraph('The server uses Express 5 with Node.js and a local SQLite database. SQLite stores tasks across server restarts without requiring a separately managed database service. The application exposes JSON endpoints and a health check; it does not serve a browser dashboard or other frontend pages.')
doc.add_paragraph('The word collaborative describes the shared collection of tasks that API clients can access. This implementation does not include user accounts, ownership, or simultaneous editing controls. It is therefore a backend foundation for collaboration rather than a secure multi-user service. Stating this boundary is important: the project fulfills the data and endpoint requirements while identifying the additional work needed before it could safely serve a public team.')
add_heading(doc,'Project scope and tools')
doc.add_paragraph('The project is organized into a server entry point, an Express app, task routes, a validation module, a database model, and a SQLite setup module. The database file is created automatically at the configured path. Environment settings use a sample `.env.example`; secrets and the local database file are excluded from version control.')
doc.add_paragraph('The server entry point loads configuration, initializes the database, and starts the HTTP listener. The Express application installs JSON parsing before mounting the task router, answers a health request, and provides a JSON fallback for unknown routes. The router owns the `/api/tasks` resource paths; the validation module checks client input; and the model translates between JavaScript task objects and SQL rows. Keeping these responsibilities in separate backend files makes a change easier to locate and review.')
add_heading(doc,'Implementation: model and persistence')
doc.add_paragraph('Each task has a generated UUID, a required title trimmed to 100 characters, optional description, completion status defaulting to false, optional due date, and automatic creation and update timestamps. SQLite constraints reinforce the title and Boolean rules, and an index on completion supports the requested filter. SQLite table definitions support defaults and constraints that protect stored values (SQLite, n.d.).')
doc.add_paragraph('The UUID is generated by the server when a new task is created. It remains stable for the life of the record and is used in the URL for reading, updating, or deleting that task. The model uses Node.js crypto.randomUUID() to create a version 4 UUID for each new record (Node.js, n.d.). Titles are trimmed before they are stored, so accidental spaces at the beginning or end do not become part of the task name. The maximum length is checked in the request validator and protected by the database schema as an additional safeguard. A title containing only spaces is rejected because it becomes empty after trimming.')
doc.add_paragraph('Descriptions are optional text and may be cleared with a null value. Completion is a Boolean rather than a free-form string, which prevents ambiguous values such as “yes” or “done.” New tasks begin incomplete when a client omits the field. The due date is accepted as a parseable date-time value and normalized to an ISO timestamp. Creation and update times are generated by the application in UTC; updates refresh `updatedAt` while preserving the original creation time. These consistent representations make JSON responses easier for different clients to consume.')
doc.add_page_break()

# Page 4: routes, validation, and live output evidence.
add_heading(doc,'Implementation: routes and validation')
doc.add_paragraph('POST /api/tasks creates a task and returns 201 with its saved representation. GET /api/tasks returns an array and supports the `completed=true` or `completed=false` filter. GET /api/tasks/:id reads one task. PUT replaces editable fields; PATCH changes only supplied fields. DELETE removes the task and returns 204.')
doc.add_paragraph('The individual endpoint reads the ID from the URL path. If the identifier does not match a stored task, the API returns a JSON error and 404 Not Found. PUT applies the supplied editable fields as a replacement-style update and requires a title, while PATCH accepts one or more fields and retains values the client did not send. Both operations return the complete saved task after updating it. DELETE removes the selected row and returns 204 No Content when successful; clients can tell that the operation worked without receiving a redundant task body.')
doc.add_paragraph('For update requests, the router first validates the body and then asks the model to find and modify the record. A valid body for an unknown identifier still results in 404, because validation does not imply that a resource exists. An empty PATCH body is rejected because it would make no change. Unknown properties are also rejected. This explicit behavior helps clients diagnose mistakes and prevents accidental persistence of fields that the model does not support.')
doc.add_paragraph('Express JSON middleware parses request bodies before the task routes validate fields. Invalid titles, values, or filters return 400; missing task IDs return JSON 404. These responses use standard HTTP status codes to communicate request outcomes (MDN contributors, n.d.). A final error handler returns a generic 500 response without exposing a stack trace. Express recommends custom error-handling middleware after routes so the application controls its error response (Express.js, n.d.).')
doc.add_paragraph('The JSON parser has a modest body-size limit and strict JSON parsing enabled. Malformed JSON is handled as a client error rather than a server crash, and oversized bodies receive 413 Payload Too Large. The fallback route returns JSON for an unrecognized path. The error handler is placed after the application routes so it can receive parser and route errors. It logs the underlying failure for local diagnosis but sends only a generic message to the client, avoiding accidental disclosure of file paths, SQL details, or stack traces.')
doc.add_page_break()

# Page 5: source figure, discussion, conclusion, and repository slot.
add_heading(doc,'Source evidence and operational notes')
doc.add_paragraph('The validation module checks the request object and trims the title before saving, keeping the same rules across task creation and updates.')
doc.add_paragraph('Validation is centralized so creation and updates share the same rules. The validator first confirms the body is a JSON object, checks each property against the supported field list, and then verifies the type and content of each supplied value. It returns a list of problems separately from the normalized fields. The route can respond with the same error format regardless of which field failed, while the model only receives fields that have passed validation. This reduces duplicated checks and makes the expected input easier to audit.')
add_heading(doc,'Results and evaluation',level=1)
doc.add_paragraph('The operational checks exercised the live API instead of relying only on static review. The verification sequence checked the health response, created a task, listed all tasks, filtered by completion, retrieved the task by its UUID, updated it using both PUT and PATCH, and deleted it. The saved verification record covers successful HTTP response codes and confirms the temporary test task was removed. Figure 6 shows the Postman 201 Created response and the saved task object. Together, the checks show that the endpoints work with the persistent model through one complete task lifecycle.')
doc.add_page_break()
add_heading(doc,'Operational considerations',level=1)
doc.add_paragraph('To run the backend, install the dependencies listed in `package.json`, copy `.env.example` to a local `.env` file if custom configuration is needed, and start the server with the documented npm command. The health endpoint confirms that the process is responding. The API can be exercised from the provided Postman collection or HTTP client file. Keeping requests and setup instructions with the source supports demonstration and makes the backend easier for another developer to reproduce.')
add_heading(doc,'Conclusion',level=1)
doc.add_paragraph('Live checks passed for task creation, listing, filtering, retrieval, both update methods, and deletion. Invalid JSON and task input returned 400; missing tasks returned 404. The API meets the assignment’s persistence and endpoint requirements. A public service would also need authentication, access control, backups, and monitoring.')
doc.add_paragraph('The project demonstrates how a structured data model, modular routes, reusable validation, and centralized error handling can work together to deliver a dependable REST API. Its compact architecture is appropriate for learning and local demonstration, and its saved artifacts make the behavior visible and repeatable. The remaining production work is clear: add users and access controls, improve operational monitoring, and deploy with a managed database and backup plan. Within its stated scope, the implementation is complete and meets the required task lifecycle.')
doc.add_paragraph('Public repository: https://github.com/THAKURI777/Week7assignment. Record the API walkthrough using WALKTHROUGH.md.')

# Appendix: include every image from the supplied demo. Each APA-style figure
# note is 50 words and each screenshot begins on its own page for readability.
doc.add_page_break()
add_heading(doc,'Appendix A: Week 7 demonstration screenshots')
figure_data=[
('Database connection and persistence source', 'This screenshot documents the backend database setup and persistence layer. It shows how the application prepares a local SQLite database for task records and connects the server to stored data. The code evidence supports the report’s description of durable storage, while allowing readers to compare the implementation with the project files.'),
('Task data model source', 'This image presents the task model used by the API. It helps identify the stored task properties and the model’s role between the routes and database. Review it alongside the written schema description to see how task identifiers, user supplied fields, completion state, due dates, and timestamps are represented by the backend.'),
('Task routes source, first view', 'This screenshot shows the first portion of the task routing implementation. The routes map HTTP requests to task operations and pass identifiers from URL parameters to the persistence layer. It provides source evidence for the collection and individual resource endpoints discussed in the report, including the API’s separation between routing and data handling.'),
('Task routes source, continuation', 'This image continues the task routes source view and complements the preceding screenshot. It helps document the remaining route logic, including update and deletion behavior. Together, the two code images show the backend endpoint collection in context and make it possible to compare the implementation with the requested REST methods and response outcomes.'),
('Task request validation source', 'This screenshot records the validation rules applied to incoming task data. It supports the report’s explanation of required titles, trimming, allowed fields, and type checks. Central validation helps keep POST and update behavior consistent, catches invalid client input before persistence, and allows the API to return a clear client error response.'),
('Postman create task: 201 Created', 'This Postman result demonstrates successful task creation. The request sends JSON to the task collection endpoint, and the response shows status 201 with the saved task representation. The generated identifier and timestamps provide visible evidence that the API accepted the request and returned the newly persisted resource to its client.'),
('Postman read all tasks: 200 OK', 'This screenshot demonstrates retrieval of the complete task collection. Postman sends a GET request to the collection endpoint and displays a successful response with an array of stored tasks. The result confirms that clients can read persisted records after creation and that the collection route returns JSON using the expected success status.'),
('Postman filter incomplete tasks: 200 OK', 'This image demonstrates optional filtering through the completed query parameter set to false. The response contains tasks that remain incomplete, showing how the endpoint narrows its results while preserving the collection route. It provides evidence for query parameter handling and allows a reviewer to inspect the request and returned JSON together.'),
('Postman read one task: 200 OK', 'This screenshot demonstrates retrieval of a single task by its UUID in the URL path. The response displays the matching object and a successful status, illustrating the individual resource endpoint. It shows that the server uses a path identifier to locate a task and returns its fields as JSON.'),
('Postman partial update: PATCH 200 OK', 'This Postman result demonstrates a partial task update with PATCH. The request changes selected fields while retaining other task values, and the response returns the updated resource. This example provides practical evidence that the API validates modifications, saves changes to the existing record, and returns a complete representation after updating.'),
('Postman full update: PUT 200 OK', 'This screenshot demonstrates the PUT update route and its successful response. The request replaces the editable task values for the identified resource, and the returned JSON shows the saved task. It complements the PATCH example by documenting both supported update methods and their expected successful status and representation.'),
('Postman delete task: 204 No Content', 'This image demonstrates successful deletion of a task using its resource identifier. Postman displays the 204 No Content status, which indicates that the server completed the removal without returning a response body. The result supports the report’s explanation of the delete lifecycle and the API’s status code signaling.'),
('Postman deleted task lookup: 404 Not Found', 'This screenshot verifies the task no longer exists after deletion. A subsequent GET request using the same identifier receives 404 Not Found, demonstrating that the delete operation affected persisted data rather than only the client display. Together with the preceding deletion result, it documents both removal and the expected missing-resource behavior.'),
]
for i,((title,note),image_path) in enumerate(zip(figure_data,demo_images),start=1):
    if i>1: doc.add_page_break()
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True
    p.add_run(f'Figure {i}. {title}.').bold=True
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True
    p.add_run().add_picture(str(image_path),width=Inches(6.8))
    n=doc.add_paragraph(); n.paragraph_format.space_before=Pt(4); n.paragraph_format.keep_together=True
    n.paragraph_format.left_indent=Inches(.5); n.paragraph_format.first_line_indent=Inches(-.5)
    n.add_run('Note. ').italic=True; n.add_run(note)

# Final page: APA 7 references, one in-text citation per source.
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True; p.add_run('References').bold=True
for author,title,url,site in [
    ('Express.js. (n.d.). ','Error handling','https://expressjs.com/en/guide/error-handling/',''),
    ('MDN contributors. (n.d.). ','HTTP response status codes','https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status',' MDN Web Docs.'),
    ('Node.js. (n.d.). ','Crypto','https://nodejs.org/api/crypto.html',' Node.js v26.15.0 documentation.'),
    ('SQLite. (n.d.). ','CREATE TABLE','https://www.sqlite.org/lang_createtable.html',''),
]:
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(.5); p.paragraph_format.first_line_indent=Inches(-.5); p.paragraph_format.line_spacing=1.0; p.paragraph_format.space_after=Pt(3)
    p.add_run(author); p.add_run(title).italic=True; p.add_run('.'+site+' '+url)

out=REPORT/'Project_Report_1500_Words_4_References.docx'
doc.save(out)
print(out)
