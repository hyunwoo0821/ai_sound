package com.ucs.audio.domain;

import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;

import java.time.LocalDate;

@Getter @Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@Entity
@Table(name = "AUDIO_FILE")
public class AudioFile {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "AUDIO_FILE_ID")
    private Long id;

    @Column(name = "AUDIO_FILE_PATH", length = 200)
    private String filePath; // S3 경로

    @Column(name = "AUDIO_FILE_NAME", length = 50)
    private String fileName;

    @Column(name = "ORIGINAL_FILE_NAME", length = 50)
    private String originalFileName;

    @Column(name = "AUDIO_FILE_TYPE", length = 50)
    private String fileType;

    // 우선 초 단위로 가정하고 number 타입 지정
    @Column(name = "AUDIO_SIZE")
    private Long audioSize;

    // 우선 bytes 단위로 가정하고 number 타입 지정
    @Column(name = "FILE_SIZE")
    private Long fileSize;

    @CreationTimestamp
    private LocalDate createAt;

    @UpdateTimestamp
    private LocalDate updateAt;

    // 관계들
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "AUDIO_ID", nullable = false)
    private Audio audio;
}
