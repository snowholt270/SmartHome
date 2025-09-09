import 'package:flutter/material.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';
import '../theme/app_spacing.dart';

class HeroCarousel extends StatefulWidget {
  final ValueChanged<String> onLanguageChanged;

  const HeroCarousel({
    super.key,
    required this.onLanguageChanged,
  });

  @override
  State<HeroCarousel> createState() => _HeroCarouselState();
}

class _HeroCarouselState extends State<HeroCarousel> {
  int _currentIndex = 0;
  final PageController _pageController = PageController();

  final List<CarouselSlide> _slides = [
    CarouselSlide(
      imageUrl: 'https://images.unsplash.com/photo-1560518883-ce09059eeffa?ixlib=rb-4.0.3&auto=format&fit=crop&w=1973&q=80',
      titleEn: 'Find Your Dream Home',
      titleFr: 'Trouvez Votre Maison de Rêve',
      descriptionEn: 'Advanced AI-powered real estate search',
      descriptionFr: 'Recherche immobilière avancée alimentée par l\'IA',
    ),
    CarouselSlide(
      imageUrl: 'https://images.unsplash.com/photo-1564013799919-ab600027ffc6?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80',
      titleEn: 'Smart Home Solutions',
      titleFr: 'Solutions de Maison Intelligente',
      descriptionEn: 'Integrated smart home technology',
      descriptionFr: 'Technologie de maison intelligente intégrée',
    ),
    CarouselSlide(
      imageUrl: 'https://images.unsplash.com/photo-1582407947304-fd86f028f716?ixlib=rb-4.0.3&auto=format&fit=crop&w=2096&q=80',
      titleEn: 'Market Analytics',
      titleFr: 'Analyses de Marché',
      descriptionEn: 'Comprehensive market insights and trends',
      descriptionFr: 'Insights et tendances du marché complets',
    ),
  ];

  @override
  void initState() {
    super.initState();
    _startAutoPlay();
  }

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  void _startAutoPlay() {
    Future.delayed(const Duration(seconds: 5), () {
      if (mounted) {
        _nextSlide();
        _startAutoPlay();
      }
    });
  }

  void _nextSlide() {
    if (_currentIndex < _slides.length - 1) {
      _pageController.nextPage(
        duration: const Duration(milliseconds: 800),
        curve: Curves.fastOutSlowIn,
      );
    } else {
      _pageController.animateToPage(
        0,
        duration: const Duration(milliseconds: 800),
        curve: Curves.fastOutSlowIn,
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 300, // 25vh equivalent
      child: Stack(
        children: [
          // PageView Carousel
          PageView.builder(
            controller: _pageController,
            onPageChanged: (index) {
              setState(() {
                _currentIndex = index;
              });
            },
            itemCount: _slides.length,
            itemBuilder: (context, index) {
              return _buildSlide(_slides[index]);
            },
          ),
          
          // Navigation Arrows
          Positioned(
            left: AppSpacing.spacing6,
            top: 0,
            bottom: 0,
            child: Center(
              child: GestureDetector(
                onTap: () {
                  if (_currentIndex > 0) {
                    _pageController.previousPage(
                      duration: const Duration(milliseconds: 800),
                      curve: Curves.fastOutSlowIn,
                    );
                  } else {
                    _pageController.animateToPage(
                      _slides.length - 1,
                      duration: const Duration(milliseconds: 800),
                      curve: Curves.fastOutSlowIn,
                    );
                  }
                },
                child: Container(
                  width: 40,
                  height: 40,
                  decoration: BoxDecoration(
                    color: Colors.white.withOpacity(0.2),
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(
                    Icons.chevron_left,
                    color: Colors.white,
                    size: 24,
                  ),
                ),
              ),
            ),
          ),
          
          Positioned(
            right: AppSpacing.spacing6,
            top: 0,
            bottom: 0,
            child: Center(
              child: GestureDetector(
                onTap: _nextSlide,
                child: Container(
                  width: 40,
                  height: 40,
                  decoration: BoxDecoration(
                    color: Colors.white.withOpacity(0.2),
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(
                    Icons.chevron_right,
                    color: Colors.white,
                    size: 24,
                  ),
                ),
              ),
            ),
          ),
          
          // Page Indicators
          Positioned(
            bottom: AppSpacing.spacing6,
            left: 0,
            right: 0,
            child: Center(
              child: Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: List.generate(
                  _slides.length,
                  (index) => Container(
                    margin: const EdgeInsets.symmetric(horizontal: 4),
                    width: 8,
                    height: 8,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: _currentIndex == index 
                          ? Colors.white 
                          : Colors.white54,
                    ),
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSlide(CarouselSlide slide) {
    return Container(
      width: double.infinity,
      height: 300,
      child: Stack(
        children: [
          // Background Image
          Positioned.fill(
            child: Image.network(
              slide.imageUrl,
              fit: BoxFit.cover,
              errorBuilder: (context, error, stackTrace) {
                return Container(
                  color: AppColors.neutralLight,
                  child: const Icon(
                    Icons.image,
                    size: 50,
                    color: AppColors.neutralMedium,
                  ),
                );
              },
            ),
          ),
          
          // Gradient Overlay
          Positioned.fill(
            child: Container(
              decoration: const BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                  colors: [
                    Color(0x4D0F172A), // 30% opacity
                    Color(0x4D2563EB), // 30% opacity
                  ],
                ),
              ),
            ),
          ),
          
          // Content
          Positioned.fill(
            child: Center(
              child: Padding(
                padding: const EdgeInsets.all(AppSpacing.spacing8),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(
                      slide.titleEn, // TODO: Use language switcher
                      style: AppTypography.heading1.copyWith(
                        color: Colors.white,
                        shadows: [
                          const Shadow(
                            color: Colors.black26,
                            offset: Offset(0, 2),
                            blurRadius: 4,
                          ),
                        ],
                      ),
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: AppSpacing.spacing4),
                    Text(
                      slide.descriptionEn, // TODO: Use language switcher
                      style: AppTypography.bodyLarge.copyWith(
                        color: Colors.white,
                        shadows: [
                          const Shadow(
                            color: Colors.black26,
                            offset: Offset(0, 1),
                            blurRadius: 2,
                          ),
                        ],
                      ),
                      textAlign: TextAlign.center,
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class CarouselSlide {
  final String imageUrl;
  final String titleEn;
  final String titleFr;
  final String descriptionEn;
  final String descriptionFr;

  const CarouselSlide({
    required this.imageUrl,
    required this.titleEn,
    required this.titleFr,
    required this.descriptionEn,
    required this.descriptionFr,
  });
}
