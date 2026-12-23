
import json

from app.analyzer import extract_skills, calculate_metrics


# Load golden dataset
with open("data/golden_resumes.json", "r") as file:
    resumes = json.load(file)


total_precision = 0
total_recall = 0

print("SKILL EXTRACTION EVALUATION")
print("=" * 40)

for item in resumes:

    expected = item["expected_skills"]

    predicted = extract_skills(item["resume"])

    precision, recall = calculate_metrics(
        expected,
        predicted
    )

    total_precision += precision
    total_recall += recall

    print("\nResume:", item["id"])
    print("Expected:", expected)
    print("Predicted:", predicted)
    print("Precision:", round(precision, 2))
    print("Recall:", round(recall, 2))


average_precision = total_precision / len(resumes)
average_recall = total_recall / len(resumes)

print("\n" + "=" * 40)
print("AVERAGE RESULTS")
print("Precision:", round(average_precision, 2))
print("Recall:", round(average_recall, 2))
