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
@Table(name = "AUDIO_TAG_MAP")
public class AudioTagMap {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "TAG_MAP_ID")
    private Long id;

    @CreationTimestamp
    private LocalDate createAt;

    // 관계들
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "AUDIO_ID", nullable = false)
    private Audio audio;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "AUDIO_TAG_ID", nullable = false)
    private AudioTag audioTag;

}
