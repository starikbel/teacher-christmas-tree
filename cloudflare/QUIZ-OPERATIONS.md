# Daily quiz operations

The main worker uses the private `teacher-tree-private-quiz-generator` service binding to generate 15 questions for the Minsk calendar day. It fails closed if the service is unavailable or produces invalid data. The question-generation source and deployment configuration are intentionally not in this public repository: the working copy is `~/quiz-private-work/generator/` and must be backed up privately. Do not publish it or its answers.

Both Workers need the same `QUIZ_GENERATOR_TOKEN` secret. The generator has `workers_dev: false` and is accessed through the service binding; it rejects requests without that token. Changing the token requires updating both Workers together. The original `QUIZ_PRIVATE_BANK` secret is not used by this version.

Before modifying the generator, run its private `node test.mjs` and independent answer checks; deploy the private service separately before deploying the main Worker. If the generator fails, the quiz returns a temporary error and does not consume an attempt. Existing rounds remain resumable and are stored separately.
