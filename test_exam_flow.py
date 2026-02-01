"""
Test script to verify the exam engine end-to-end.
Tests the complete flow: start -> answer questions -> get summary.
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_exam_flow():
    """Test complete exam flow."""
    
    print("=" * 80)
    print("TESTING EXAM ENGINE - END TO END")
    print("=" * 80)
    
    # Step 1: Start an attempt
    print("\n[1] Starting exam attempt...")
    start_response = requests.post(
        f"{BASE_URL}/attempt/start",
        json={
            "subject_id": 1,
            "num_questions": 5,
            "topic_ids": None
        }
    )
    
    if start_response.status_code != 200:
        print(f"❌ Failed to start attempt: {start_response.text}")
        return
    
    start_data = start_response.json()
    attempt_id = start_data["attempt_id"]
    total_questions = start_data["total_questions"]
    
    print(f"✅ Attempt started!")
    print(f"   Attempt ID: {attempt_id}")
    print(f"   Total Questions: {total_questions}")
    print(f"   Start Time: {start_data['start_time']}")
    
    # Step 2: Answer all questions
    print(f"\n[2] Answering {total_questions} questions...")
    
    for i in range(total_questions):
        # Get next question
        next_response = requests.get(
            f"{BASE_URL}/mcq/next",
            params={"attempt_id": attempt_id}
        )
        
        if next_response.status_code != 200:
            print(f"❌ Failed to get question {i+1}: {next_response.text}")
            break
        
        mcq_data = next_response.json()
        print(f"\n   Question {mcq_data['question_number']}/{mcq_data['total_questions']}")
        print(f"   Topic: {mcq_data['topic']}")
        print(f"   Type: {mcq_data['type']}")
        print(f"   Q: {mcq_data['question_text'][:80]}...")
        
        # Display options
        for opt in mcq_data['options']:
            print(f"      {chr(65 + opt['index'])}. {opt['text'][:60]}...")
        
        # Submit answer (randomly select first option for testing)
        selected_option = 0
        submit_response = requests.post(
            f"{BASE_URL}/mcq/submit",
            json={
                "attempt_id": attempt_id,
                "mcq_id": mcq_data['mcq_id'],
                "selected_option_index": selected_option
            }
        )
        
        if submit_response.status_code != 200:
            print(f"❌ Failed to submit answer: {submit_response.text}")
            break
        
        submit_data = submit_response.json()
        result = "✅ CORRECT" if submit_data['is_correct'] else "❌ WRONG"
        print(f"   Answer: {chr(65 + selected_option)} - {result}")
        print(f"   Correct Answer: {chr(65 + submit_data['correct_option_index'])}")
    
    # Step 3: Get summary
    print(f"\n[3] Getting attempt summary...")
    summary_response = requests.get(
        f"{BASE_URL}/attempt/summary",
        params={"attempt_id": attempt_id}
    )
    
    if summary_response.status_code != 200:
        print(f"❌ Failed to get summary: {summary_response.text}")
        return
    
    summary = summary_response.json()
    
    print("\n" + "=" * 80)
    print("EXAM SUMMARY")
    print("=" * 80)
    print(f"Attempt ID: {summary['attempt_id']}")
    print(f"Start Time: {summary['start_time']}")
    print(f"End Time: {summary['end_time']}")
    print(f"Total Questions: {summary['total_questions']}")
    print(f"Correct Answers: {summary['correct_answers']}")
    print(f"Accuracy: {summary['accuracy']}%")
    
    print("\nTopic-wise Performance:")
    for topic_perf in summary['topic_wise_performance']:
        print(f"  - {topic_perf['topic']}: {topic_perf['correct']}/{topic_perf['total']} ({topic_perf['accuracy']}%)")
    
    print("\n✅ Exam flow test completed successfully!")
    print("=" * 80)

if __name__ == "__main__":
    try:
        # First check if server is running
        health = requests.get(f"{BASE_URL}/")
        if health.status_code == 200:
            print(f"✅ Server is running: {health.json()['message']}\n")
            test_exam_flow()
        else:
            print("❌ Server is not responding")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure Docker is running:")
        print("   docker-compose up")
