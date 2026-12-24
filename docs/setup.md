# Set up the agent in Dify

You need a Dify account and a model provider. The workflow is set to Claude Sonnet 5.5, and you can choose another model. Labels in Dify may differ slightly from the ones here.

## 1. Create the two knowledge bases

Do this once for `knowledge/saas-onboarding.txt` and once for `knowledge/geospatial-apis.txt`. Keep them separate.

1. In Dify, open **Knowledge** and create a knowledge base. Choose **Import from file** and upload one file.
2. Under chunk settings, choose **General** and set:
   - **Delimiter:** `\n\n`
   - **Maximum chunk length:** 1024
   - **Delete all URLs and email addresses:** off. If this is on, the source links are lost.
3. Select **Preview Chunk**. You should see 10 chunks, each starting with "Topic ID".
4. For the index method, choose **High Quality** if you have an embedding model. Otherwise choose **Economical**, which matches on keywords and is less accurate.
5. Select **Save & Process**, and wait until the file is ready.

## 2. Import the workflow

1. In **Studio**, choose to import a DSL file and select `dify/ai-learning-path-agent.yml`.
2. If Dify warns about the DSL version, continue.

## 3. Connect the parts that belong to your account

1. Open **Search SaaS onboarding** and add your SaaS knowledge base.
2. Open **Search geospatial APIs** and add your geospatial knowledge base.
3. In both, check that **Top K** is 8.
4. Open **Write learning path** and check the model. If Claude Sonnet 5.5 is not available, choose another Claude model.

## 4. Test and publish

1. Select **Test Run**. Use `geospatial_apis`, `developer`, `beginner`, and the goal "Make a first request and read the GeoJSON response".
2. Check that `status` is `ok` and that each step has a `source_url`.
3. Select **Publish**. The API runs only the published version, so publish again after every change.

## 5. Call the API

1. Follow the [tutorial](tutorial.md) to create a key and send a request.
2. From the project folder, run `python3 tests/run_tests.py`.

A full test run uses 7 workflow runs.
