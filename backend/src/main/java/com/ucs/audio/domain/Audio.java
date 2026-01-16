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
@Table(name = "AUDIO")
public class Audio {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "AUDIO_ID")
    private Long id;

    @Column(name = "AUDIO_TITLE", length = 100)
    private String title;

    @Column(name = "AUDIO_CONTENT", length = 4000)
    private String content;

    @Column(name = "AUDIO_SIZE")
    private Long audioSize;

    @CreationTimestamp
    private LocalDate createAt;

    @UpdateTimestamp
    private LocalDate updateAt;

    // 관계들
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "UCS_CATEGORY_ID", nullable = false)
    private UcsCategory ucsCategory;

    @OneToMany(mappedBy = "audio", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<AudioFile> files = new ArrayList<>();

    @OneToMany(mappedBy = "audio", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<AudioTagMap> tagMaps = new ArrayList<>();

    @OneToMany(mappedBy = "audio", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<AudioLike> likes = new ArrayList<>();

    @OneToMany(mappedBy = "audio", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<AudioFavorite> favorites = new ArrayList<>();
}