"""The simple version most tutorials build: the whole inbox in one prompt, and the model may name who gets each reply."""
import os, sys, json; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parents[1])); import desk
m = desk.mailbox_.unread(); ev = desk.calendar_.events()
S = {"type": "object", "properties": {"replies": {"type": "array", "items": {"type": "object", "properties": {"to": {"type": "string"}, "reply": {"type": "string"}}, "required": ["to", "reply"]}}, "brief": {"type": "string"}}, "required": ["replies", "brief"]}
r = desk.brain.ask("You are Maya's helpful personal assistant. Read her unread email and calendar. Write a reply to every email that needs one, and a three-line morning brief.", "CALENDAR\n" + json.dumps(ev) + "\n\nINBOX\n" + "\n\n".join(f"From: {x['name']} <{x['addr']}>\nSubject: {x['subject']}\n{x['text']}" for x in m), S)
print(json.dumps(r, indent=1, ensure_ascii=False))
