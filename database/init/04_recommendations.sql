-- Связь вопроса с соответствующим уроком
ALTER TABLE questions
ADD COLUMN lesson_id BIGINT;

ALTER TABLE questions
ADD CONSTRAINT fk_questions_lesson
    FOREIGN KEY (lesson_id)
    REFERENCES lessons(id)
    ON DELETE SET NULL;


-- Рекомендации по результатам прохождения квиза
CREATE TABLE recommendations (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    attempt_id BIGINT NOT NULL,
    lesson_id BIGINT NOT NULL,

    CONSTRAINT fk_recommendations_attempt
        FOREIGN KEY (attempt_id)
        REFERENCES quiz_attempts(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_recommendations_lesson
        FOREIGN KEY (lesson_id)
        REFERENCES lessons(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_recommendations_attempt_lesson
        UNIQUE (attempt_id, lesson_id)
);