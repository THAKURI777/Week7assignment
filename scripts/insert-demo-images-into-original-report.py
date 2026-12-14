from pathlib import Path
from zipfile import ZipFile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'Week7assignment.docx'
DEMO = ROOT / 'Week7demo.docx'
OUTPUT = ROOT / 'Week7assignment_Updated.docx'
MEDIA = ROOT / 'collaborative-todo-api' / 'report' / 'screenshots'
MEDIA.mkdir(parents=True, exist_ok=True)

with ZipFile(DEMO) as archive:
    images = []
    for number in range(1, 14):
        member = f'word/media/image{number}.png'
        image_path = MEDIA / f'week7demo-image-{number:02d}.png'
        image_path.write_bytes(archive.read(member))
        images.append(image_path)

doc = Document(SOURCE)

# Keep the supplied report as the base. Remove only its two old evidence figures
# so the replacement demo screenshots do not appear twice.
for paragraph_index, paragraph in enumerate(list(doc.paragraphs)):
    text = paragraph.text.strip()
    has_picture = bool(paragraph._p.xpath('.//a:blip'))
    if (text.startswith('Figure 1 Postman response after task creation')
            or text.startswith('Figure 2 Source excerpt showing task request validation')
            or text.startswith('Note. This figure')
            or text.startswith('Note. The complete code')
            or (has_picture and paragraph_index != 0)):
        paragraph._element.getparent().remove(paragraph._element)

paragraphs = doc.paragraphs

# Make only the small scope/result corrections needed to match this backend-only
# assignment and the actual Postman evidence; preserve the rest of the report.
intro = next(p for p in paragraphs if p.text.startswith('The project provides a persistent REST API'))
intro.text = (
    'The project provides a persistent REST API for a collaborative to-do list. '
    'Clients can create tasks, access all tasks or one task, filter by completion, '
    'update task fields, and delete a task. API clients such as Postman access the '
    'task data through resource-based paths and standard HTTP methods. Frontend work '
    'is outside the scope of this backend assignment and can be developed later. '
    'The code does not contain user accounts, user ownership, or parallel editing '
    'controls, so it is a foundation for collaboration rather than a secure '
    'multi-user service. This boundary clarifies that the project meets the data '
    'and endpoint requirements while identifying additional work needed before '
    'serving a public team.'
)
scope = next(p for p in paragraphs if p.text.startswith('In many ways, the project is divided'))
scope.text = scope.text.replace('it serves the static dashboard;', 'it accepts JSON request bodies;')
ops = next(p for p in paragraphs if p.text.startswith('To actually run the service'))
ops.text = ops.text.replace('the task dashboard can be called from', 'the API can be tested using')
results = next(p for p in paragraphs if p.text.startswith('The operational checks used the live application'))
results.text = (
    'The operational checks used the live API rather than static review. The sequence '
    'checked the health response, created a task, listed all tasks, filtered by completion, '
    'retrieved a task by UUID, updated it using PUT and PATCH, and deleted it. Successful '
    'requests returned the expected 200, 201, or 204 status codes. Invalid input returned '
    '400, and a request for a missing or deleted task returned 404. The screenshots below '
    'show the source code and Postman results for these checks.'
)

# Update the figure list in place, without changing the report's overall structure.
fig_list = [p for p in doc.paragraphs if p.style.name == 'table of figures']
if fig_list:
    fig_list[0].text = 'Figures 1–13. Week 7 demonstration screenshots placed beside related discussion.'
    for p in fig_list[1:]:
        p._element.getparent().remove(p._element)

notes = [
    'This screenshot documents the database setup and persistence layer. It shows how the application prepares a local SQLite database for task records and connects the server to stored data. The code evidence supports the report’s description of durable storage and can be compared with the project files.',
    'This image presents the task model used by the API. It identifies the stored task properties and the model’s role between routes and the database. Review it alongside the schema description to see how task identifiers, client supplied fields, completion state, due dates, and timestamps are represented by the backend.',
    'This screenshot shows the first portion of the task routing implementation. The routes map HTTP requests to task operations and pass identifiers from URL parameters to the persistence layer. It provides source evidence for the collection and individual resource endpoints discussed in the report, including the separation between routing and data handling.',
    'This image continues the task routes source view and complements the preceding screenshot. It documents the remaining route logic, including update and deletion behavior. Together, the two code images show the backend endpoint collection in context and let the reader compare the implementation with the requested REST methods and response outcomes.',
    'This screenshot records the validation rules applied to incoming task data. It supports the report’s explanation of required titles, trimming, allowed fields, and type checks. Central validation keeps POST and update behavior consistent, catches invalid client input before persistence, and allows the API to return a clear client error response.',
    'This Postman result demonstrates successful task creation. The request sends JSON to the task collection endpoint, and the response shows status 201 with the saved task representation. The generated identifier and timestamps provide visible evidence that the API accepted the request and returned the newly persisted resource to its client.',
    'This screenshot demonstrates retrieval of the complete task collection. Postman sends a GET request to the collection endpoint and displays a successful response with an array of stored tasks. The result confirms that clients can read persisted records after creation and that the collection route returns JSON using the expected success status.',
    'This image demonstrates optional filtering through the completed query parameter set to false. The response contains tasks that remain incomplete, showing how the endpoint narrows its results while preserving the collection route. It provides evidence for query parameter handling and lets a reviewer inspect the request and returned JSON together.',
    'This screenshot demonstrates retrieval of a single task by its UUID in the URL path. The response displays the matching object and a successful status, illustrating the individual resource endpoint. It shows that the server uses a path identifier to locate a task and returns its fields as JSON.',
    'This Postman result demonstrates a partial task update with PATCH. The request changes selected fields while retaining other task values, and the response returns the updated resource. This example provides practical evidence that the API validates modifications, saves changes to the existing record, and returns a complete representation after updating.',
    'This screenshot demonstrates the PUT update route and its successful response. The request replaces the editable task values for the identified resource, and the returned JSON shows the saved task. It complements the PATCH example by documenting both supported update methods and their expected successful status and representation.',
    'This image demonstrates successful deletion of a task using its resource identifier. Postman displays the 204 No Content status, which indicates that the server completed the removal without returning a response body. The result supports the report’s explanation of the delete lifecycle and the API’s status code signaling.',
    'This screenshot verifies the task no longer exists after deletion. A subsequent GET request using the same identifier receives 404 Not Found, demonstrating that the delete operation affected persisted data rather than only the client display. Together with the preceding deletion result, it documents both removal and the expected missing-resource behavior.',
]

def add_after(anchor, figure_number, title, image_path, note):
    caption = OxmlElement('w:p')
    anchor._p.addnext(caption)
    cap = Paragraph(caption, anchor._parent)
    cap.style = doc.styles['Caption']
    cap.paragraph_format.keep_with_next = True
    cap.add_run(f'Figure {figure_number}. {title}.')

    image_p_xml = OxmlElement('w:p')
    caption.addnext(image_p_xml)
    image_p = Paragraph(image_p_xml, anchor._parent)
    image_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_p.paragraph_format.keep_with_next = True
    image_p.add_run().add_picture(str(image_path), width=Inches(5.7))

    note_xml = OxmlElement('w:p')
    image_p_xml.addnext(note_xml)
    note_p = Paragraph(note_xml, anchor._parent)
    note_p.paragraph_format.left_indent = Inches(.5)
    note_p.paragraph_format.first_line_indent = Inches(-.5)
    note_p.paragraph_format.space_after = Pt(6)
    note_p.paragraph_format.keep_together = True
    note_p.add_run('Note. ').italic = True
    note_p.add_run(note)
    return note_p

def find_anchor(start):
    return next(p for p in doc.paragraphs if p.text.startswith(start))

# Source evidence sits alongside the related implementation discussion.
source_anchor = find_anchor('On the whole, each task has a generated UUID')
source_anchor = add_after(source_anchor, 1, 'Database setup and persistence source', images[0], notes[0])
source_anchor = add_after(source_anchor, 2, 'Task data model source', images[1], notes[1])
route_anchor = find_anchor('POST /api/tasks creates a task')
route_anchor = add_after(route_anchor, 3, 'Task routes source, first view', images[2], notes[2])
route_anchor = add_after(route_anchor, 4, 'Task routes source, continuation', images[3], notes[3])
add_after(find_anchor('In real world scenarios, the validator first ensures'), 5, 'Task request validation source', images[4], notes[4])

# The eight Postman captures follow the results paragraph they support.
results_anchor = find_anchor('The operational checks used the live API')
for image_index in range(5, 13):
    results_anchor = add_after(results_anchor, image_index + 1,
              ['Postman task creation: 201 Created', 'Postman read all tasks: 200 OK',
               'Postman incomplete-task filter: 200 OK', 'Postman read one task: 200 OK',
               'Postman partial update: PATCH 200 OK', 'Postman full update: PUT 200 OK',
               'Postman delete task: 204 No Content', 'Postman deleted-task lookup: 404 Not Found'][image_index - 5],
              images[image_index], notes[image_index])

doc.save(OUTPUT)
print(OUTPUT)
