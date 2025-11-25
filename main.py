import os
from dotenv import load_dotenv
from src.ingestion import get_transcript, chunk_transcript
from src.processing import extract_claims, generate_search_query
from src.verification import verify_claim, judge_claim
from src.reporting import save_results, generate_readable_report

def main():
    load_dotenv()
    print("TubeTruth: YouTube Video Fact-Checker Initialized")
    
    if not os.getenv("TAVILY_API_KEY"):
        print("Warning: TAVILY_API_KEY not found in environment variables.")
    if not os.getenv("GOOGLE_API_KEY"):
        print("Warning: GOOGLE_API_KEY not found in environment variables.")

    # Test Ingestion
    test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw" # Me at the zoo
    print(f"\nTesting ingestion for: {test_url}")
    
    transcript = get_transcript(test_url)
    if transcript:
        print(f"Transcript fetched. Length: {len(transcript)} items.")
        chunks = chunk_transcript(transcript, chunk_size=5)
        print(f"Chunked into {len(chunks)} chunks.")
        
        all_results = []
        
        # Process first chunk for testing
        if chunks:
            first_chunk = chunks[0]
            print(f"\nProcessing Chunk 1: {first_chunk['text'][:100]}...")
            
            # 1. Extract Claims
            print("Extracting claims...")
            claims = extract_claims(first_chunk['text'])
            print(f"Found {len(claims)} claims.")
            
            # 2. Verify & Judge Claims
            for item in claims:
                claim_text = item.get('claim')
                if claim_text:
                    print(f"\nVerifying Claim: {claim_text}")
                    query = generate_search_query(claim_text)
                    print(f"Generated Query: {query}")
                    
                    evidence = verify_claim(query)
                    print(f"Evidence Found: {len(evidence) if evidence else 0} chars")
                    
                    judgment = judge_claim(claim_text, evidence)
                    print(f"Judgment: {judgment.get('status')}")
                    
                    # Combine all info
                    result_item = {
                        'timestamp': item.get('timestamp', first_chunk['start']), # Use chunk start if claim timestamp missing
                        'claim': claim_text,
                        'query': query,
                        'evidence': evidence,
                        'judgment': judgment
                    }
                    all_results.append(result_item)
        
        # 3. Report
        if all_results:
            save_results(all_results)
            print("\n" + "="*30)
            print(generate_readable_report(all_results))
            print("="*30)
            
    else:
        print("Failed to fetch transcript.")

if __name__ == "__main__":
    main()
