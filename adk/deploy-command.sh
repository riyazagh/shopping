adk deploy agent_engine \
    --project=shopify-agent-test-483222 \
    --region=us-central1 \
    --staging_bucket=gs://shopify-adk-test-bucket \
    --display_name="Syntra Agent" \
    ./main_agent # file address of the agent to deploy