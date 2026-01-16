package com.ucs.audio.domain;

import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

@Getter @Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@Entity
@Table(name = "AUDIO_TAG")
public class AudioTag {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "AUDIO_TAG_ID")
    private Long id;

    @Column(name = "TAG_TITLE", length = 100)
    private String title;

    @CreationTimestamp
    private LocalDate createAt;

    @UpdateTimestamp
    private LocalDate updateAt;

    // 관계들
    @OneToMany(mappedBy = "audioTag", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<AudioTagMap> tagMaps = new ArrayList<>();
}