# Этап сборки приложения
FROM maven:3-eclipse-temurin-25 AS builder

WORKDIR /app

# Копирование конфигурации Maven
COPY pom.xml .

# Копирование исходного кода
COPY src ./src

# Сборка приложения
RUN mvn -B clean package -DskipTests


# Этап запуска приложения
FROM eclipse-temurin:25-jre

WORKDIR /app

# Копирование собранного приложения
COPY --from=builder /app/target/learnspace-java-1.0.0.jar app.jar

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "app.jar"]