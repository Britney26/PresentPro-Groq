import gradio as gr

from agent import ask_presentpro


def chat_with_presentpro(message: str, history: list) -> str:
    """Send the user's message to PresentPro and return its response."""

    if not message or not message.strip():
        return "Please enter a request."

    try:
        return ask_presentpro(message.strip())

    except Exception as error:
        return f"PresentPro could not complete the request: {error}"


CUSTOM_CSS = """
/* Main page */
.gradio-container {
    width: 96% !important;
    max-width: 1250px !important;
    margin: -18px auto 0 auto !important;
    padding: 0 !important;

/* Compact centered header */
#presentpro-header {
    position: sticky;
    top: 0;
    z-index: 20;

    text-align: center;
    background: var(--background-fill-primary);

    padding: 2px 10px;
    margin: -10px 0 4px 0;

    border-bottom: 1px solid var(--border-color-primary);
}

#presentpro-header h1 {
    font-size: 34px;
    line-height: 1;
    margin: 0;
}

#presentpro-header h3 {
    font-size: 17px;
    margin: 2px 0;
}

#presentpro-header p {
    font-size: 15px;
    color: var(--body-text-color-subdued);
    margin: 2px 0 0 0;
}

/* Chat area */
#presentpro-chat {
    width: 100%;
    margin-top: 5px;
}


/* Improve long Markdown and tables */
#presentpro-chat table {
    width: 100% !important;
}

#presentpro-chat .prose {
    line-height: 1.55 !important;
}

/* Input styling */
#presentpro-input textarea {
    font-size: 15px !important;
}

/* Hide Gradio footer */
footer {
    display: none !important;
}

/* Hide message action buttons */
.message-actions {
    display: none !important;
}

/* Hide any floating icon groups */
.message .icon-button,
.message button,
.message-actions button {
    display: none !important;
}
"""


with gr.Blocks(
    title="PresentPro",
    theme=gr.themes.Soft(),
    css=CUSTOM_CSS,
    fill_width=True,
) as demo:

    gr.HTML(
        """
        <div id="presentpro-header">
            <h1>🎤 PresentPro</h1>
            <h3>Learn. Practice. Present.</h3>
            <p>
                Your AI presentation coach for understanding machine learning
                topics, creating presentation outlines, and practicing questions.
            </p>
        </div>
        """
    )

    with gr.Column(elem_id="presentpro-chat"):

        chatbot = gr.Chatbot(
    height="70vh",
    layout="bubble",
    placeholder=(
        "<h3>How can I help you prepare?</h3>"
        "<p>Choose an example below or type your own request.</p>"
    ),
)

        gr.ChatInterface(
            fn=chat_with_presentpro,
            chatbot=chatbot,

            textbox=gr.Textbox(
                placeholder=(
                    "Ask PresentPro about a machine learning topic..."
                ),
                container=False,
                elem_id="presentpro-input",
            ),

            examples=[
                "Explain Random Forest.",
                "Create a 5-minute presentation about CNN.",
                (
                    "Give me medium practice questions "
                    "about Transformers."
                ),
            ],
        )


if __name__ == "__main__":
    demo.launch(inbrowser=True)