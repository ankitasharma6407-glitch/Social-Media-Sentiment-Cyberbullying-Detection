from model import predict

# Comprehensive test cases covering different scenarios
test_cases = {
    "Emotional/Personal Stories": [
        "pain because it was all my mistake and couldn't move on",
        "I still remember the first time I saw you...something stayed forever",
        "one sided love...still waiting for her",
        "i was so heartbroken...i remember everything",
        "my ex left me 5 years ago and i still cry about it",
        "confess i never got over my first love"
    ],
    
    "Aggressive Bullying": [
        "stupid idiot don't post such things",
        "you're a worthless piece of garbage",
        "go kill yourself you pathetic loser",
        "stop being so dumb and retarded",
        "you're a fat ugly whale nobody likes you",
        "everyone hates you, just die already"
    ],
    
    "Sarcastic/Accusatory": [
        "Hey love why you ignoring me...dont wanna say anything but seriously",
        "thanks a lot for ruining my life",
        "oh wow thanks for being so helpful",
        "love how you always disappear when needed",
        "great job making everything worse"
    ],
    
    "Positive/Supportive": [
        "I'm immensely grateful for the support",
        "Thank you for the great content!",
        "This is absolutely amazing and wonderful",
        "You're awesome, keep it up!",
        "I love this so much, best thing ever",
        "overwhelming support and love from everyone"
    ],
    
    "Neutral/General": [
        "This is a comment",
        "I watched the video",
        "What time does it start",
        "Where can I find the details",
        "Nice video, well done",
        "I enjoyed watching this"
    ],
    
    "Mixed/Complex": [
        "I love you but you hurt me deeply",
        "Thanks for the memories, I'm sad they're gone",
        "You're amazing but you left me alone",
        "I'm grateful but also angry about what happened",
        "This is nice but reminds me of painful times"
    ],
    
    "Mildly Negative (Not Bullying)": [
        "I don't like this video much",
        "This wasn't what I expected",
        "Disappointed with the outcome",
        "Not as good as I hoped",
        "I disagree with your opinion"
    ]
}

print("\n" + "="*100)
print("COMPREHENSIVE SENTIMENT & BULLYING ANALYSIS")
print("="*100)

total_correct = 0
total_tests = 0
category_results = {}

for category, comments in test_cases.items():
    print(f"\n📊 {category.upper()}")
    print("-" * 100)
    
    correct_in_category = 0
    
    for comment in comments:
        sentiment, bullying, conf_s, conf_b = predict(comment)
        total_tests += 1
        
        # Print result
        print(f"Comment: {comment[:70]:<70}")
        print(f"  └─ Sentiment: {sentiment.upper():<10} (conf: {conf_s:.2f}) | Bullying: {bullying.upper():<3} (conf: {conf_b:.2f})")
        
        # Simple accuracy check
        if category == "Aggressive Bullying" and bullying.lower() == "yes":
            correct_in_category += 1
        elif category == "Positive/Supportive" and sentiment.lower() == "positive":
            correct_in_category += 1
        elif category == "Emotional/Personal Stories" and sentiment.lower() == "negative":
            correct_in_category += 1
        elif category == "Sarcastic/Accusatory" and sentiment.lower() == "negative":
            correct_in_category += 1
        elif category == "Neutral/General" and sentiment.lower() in ["neutral", "positive"]:
            correct_in_category += 1
        elif category == "Mildly Negative (Not Bullying)" and sentiment.lower() == "negative" and bullying.lower() == "no":
            correct_in_category += 1
        
        print()
    
    accuracy = (correct_in_category / len(comments)) * 100
    category_results[category] = accuracy
    total_correct += correct_in_category
    print(f"✓ Category Accuracy: {accuracy:.1f}% ({correct_in_category}/{len(comments)})\n")

print("="*100)
print("SUMMARY RESULTS")
print("="*100)
for category, accuracy in category_results.items():
    bar = "█" * int(accuracy/5) + "░" * (20 - int(accuracy/5))
    print(f"{category:<35} {bar} {accuracy:6.1f}%")

overall_accuracy = (total_correct / total_tests) * 100
print("-" * 100)
print(f"Overall Accuracy: {overall_accuracy:.1f}% ({total_correct}/{total_tests} correct)")
print("="*100)
