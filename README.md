# Pharmacy Recommendation Service Project
Generate advice for user about medicines and health advice before using drug

## Service
### Backend
- Chatbot system using:  
  + LLM model: fine-tuned model Llama-3.2-3B-Instruct-bnb-4bit using Unsloth  
  + RAG implementation with 2 stage bi-encoder and drug-encoder model  
- Drug search:  
  + Using knn provided by Elasticsearch query result  
  + 2 stages retrieval including bi-encoder and cross-encoder integrate with simple xAI using sigmoid function  
- LoadBalancer: a simple, 3 loadbalancer with 1 destination( localhost project)  

### Frontend
Pure AI-generated using anti-gravity  

## Prepare
- Download the dataset in the link below to get **medicines.csv** and bring it to the **backend/data/** folder
- Since the model are too big to push on Github, you must export Unsloth your fine-tune model in the project folder( I will update it later on)

First, make sure to get a cleaned medicines file that can be used for later on by running file **backend/data/clean_data.py** directly, you will get **medicines_enriched.csv** file  
Next, in the root directory, run command:  
```
docker compose up --build -d
```
Wait for about 2 minutes to build up, if it's you first time run the project, you will have to wait the **indexing and pushing data to Elastichsearch**( pretty long)  

Then, in the /frontend directory, run:  
```
npm run dev
```

You can check the service through **localhost**( usually http://localhost:5173)  

## Dataset
https://www.kaggle.com/code/omarshokrani/cleaned-medicines-dataset-dashboard
