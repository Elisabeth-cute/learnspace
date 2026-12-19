package com.learnspace.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.util.Map;

/**
 * Общий обработчик ошибок REST API.
 */
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(IllegalArgumentException.class)
    public ResponseEntity<Map<String, String>> handleInvalidData(
            IllegalArgumentException exception
    ) {
        return ResponseEntity.badRequest().body(
            Map.of(
                "status", "error",
                "message", exception.getMessage()
            )
        );
    }
}