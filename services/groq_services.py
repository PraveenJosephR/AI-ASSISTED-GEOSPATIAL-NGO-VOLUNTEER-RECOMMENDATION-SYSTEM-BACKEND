from dotenv import load_dotenv
from groq import Groq
from services.filter_service import get_active_work_types
import json
from datetime import datetime, timedelta
from services.filter_service import get_filtered_jobs

load_dotenv()

client = Groq()


def get_groq_response(prompt: str) -> str:
    work_types = get_active_work_types()


    work_types_text = work_types
    output_format=get_output_json()
    final_prompt = f"""
        Extract volunteering filters from the user's request.

        AVAILABLE ACTIVITIES:
        {work_types}

        REQUIRED JSON FORMAT:
        {output_format}

        RULES:
        1. Return ONLY valid JSON. No explanations or markdown.
        2. work_type must be the ID of the matching activity.
        3. If no activity is mentioned, use "".
        4. Match activities by meaning, not just exact words.
        5. Extract max_distance in kilometers as a number.
        6. If distance is not mentioned, use "".
        7. Convert relative dates such as today, tomorrow, this weekend,
        next weekend, weekdays, etc. into actual dates.
        8.Weekend means Saturday to Sunday, weekday is Monday to Friday
        8. Use the current date and time as the reference:
        {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        9. Use 24-hour time in YYYY-MM-DD HH:MM:SS format.
        10. If only a date is provided without a time:
            - start_datetime = 00:00:00 of the start date.
            - end_datetime range is provided, use those times.
        12. If only a start time is provided, use it as the start time.
        13. If no date is provided, use "" for start_datetime and end_datetime.
        14. If no time is provided but a date is given, use the full-day range.
        15. Do not invent missing information.

        USER REQUEST:
        {prompt}
        """
    # print(final_prompt)
    # return final_prompt

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": "You extract structured volunteering filters. Return valid JSON only."
            },
            {
                "role": "user",
                "content": final_prompt
            }
        ],
        temperature=0,
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    # Validate that the response is valid JSON
    try:
        parsed_result = json.loads(result)
        jobs = get_filtered_jobs(parsed_result)

        return {
            "filters": parsed_result,
            "count": len(jobs),
            "jobs": jobs
        }
    except (json.JSONDecodeError, TypeError):
        raise ValueError(f"Invalid JSON returned by Groq: {result}")

def get_output_json():
    now = datetime.now()

    data = {
        "start_datetime": (now + timedelta(days=1)).replace(
            hour=15, minute=30, second=0, microsecond=0
        ).strftime("%Y-%m-%d %H:%M:%S"),

        "end_datetime": (now + timedelta(days=3)).replace(
            hour=21, minute=0, second=0, microsecond=0
        ).strftime("%Y-%m-%d %H:%M:%S"),

        "max_distance": "5",
        "work_type": "3"
    }

    return json.dumps(data)