package com.example.bp.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;
import org.springframework.beans.factory.annotation.Value;

import java.util.Map;

@RestController
public class AiController {

    @Value("${ai.base-url}")
    private String aiBaseUrl;
    private final RestTemplate restTemplate;

    public AiController(RestTemplate restTemplate) {
        this.restTemplate = restTemplate;
    }

    @GetMapping("/api/ai/health")
    public Map<String, Object> aiHealth() {
        String url = aiBaseUrl + "/health";
        System.out.println("AI CALL URL = " + url);
        return restTemplate.getForObject(url, Map.class);
    }
}
