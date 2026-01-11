package com.example.bp.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import java.util.Map;

@RestController
public class AiController {

    private final RestTemplate restTemplate;

    public AiController(RestTemplate restTemplate) {
        this.restTemplate = restTemplate;
    }

    @GetMapping("/ai/health")
    public Map<String, Object> aiHealth() {
        String fastApiUrl = "http://localhost:8000/health";

        Map response = restTemplate.getForObject(fastApiUrl, Map.class);
        return response;
    }
}
