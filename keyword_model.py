# keyword_model.py
# Author: Tristan Riggs


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "booking" in text:
            return {
                "tool": "look_up_booking",
                "arguments": {"booking_id": last["content"]},
            }
        if "class" in text:
            return {"tool": "check_class", "arguments": {"class_id": last["content"]}}
        if "hello" in text:
            return {"text": "Hello! How can I help you today?"}
        return {
            "text": "I'm not sure how to help with that. I can check a booking or class."
        }
