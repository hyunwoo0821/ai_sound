package com.ucs.board.domain;

import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDate;

@Getter @Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@Entity
@Table(name = "QNA_ATTACH_FILE")
public class QnaAttachFile {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "QNA_FILE_ID")
    private Long id;

    @Column(name = "QNA_FILE_PATH", length = 200)
    private String filePath; // S3 경로

    @Column(name = "QNA_FILE_NAME", length = 50)
    private String fileName;

    @Column(name = "ORIGIN_FILE_NAME", length = 50)
    private String originFileName;

    @Column(name = "QNA_FILE_TYPE", length = 50)
    private String fileType; // 확장자

    @Column(name = "QNA_FILE_SIZE")
    private Long fileSize;

    @CreationTimestamp
    private LocalDate createAt;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "QNA_ID", nullable = false)
    private QnaBoard qnaBoard;
}
