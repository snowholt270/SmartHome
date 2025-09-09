import 'package:flutter/material.dart';
import '../theme/app_colors.dart';
import '../theme/app_spacing.dart';
import '../widgets/app_app_bar.dart';
import '../widgets/app_footer.dart';
import '../widgets/app_button.dart';
import '../widgets/app_card.dart';
import '../widgets/hero_carousel.dart';
import '../widgets/language_switcher.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  String currentLanguage = 'EN';
  final PageController _pageController = PageController();

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final screenWidth = MediaQuery.of(context).size.width;
    final isDesktop = screenWidth > 1024;
    final isTablet = screenWidth > 768 && screenWidth <= 1024;
    
    return Scaffold(
      appBar: AppAppBarWithLogo(
        title: 'SmartHome Realtor',
        actions: [
          AppBarLanguageSwitcher(
            currentLanguage: currentLanguage,
            onLanguageChanged: (language) {
              setState(() {
                currentLanguage = language;
              });
            },
          ),
          const SizedBox(width: AppSpacing.spacing4),
        ],
      ),
      body: SingleChildScrollView(
        child: Column(
          children: [
            // Hero Section
            HeroCarousel(
              onLanguageChanged: (language) {
                setState(() {
                  currentLanguage = language;
                });
              },
            ),
            
            // App Description Section
            _buildAppSection(isDesktop, isTablet),
            
            // Download Section
            _buildDownloadSection(isDesktop, isTablet),
            
            // About Section
            _buildAboutSection(isDesktop, isTablet),
            
            // Footer
            AppFooter(
              companyName: 'SmartHome Realtor',
              tagline: currentLanguage == 'FR' 
                  ? 'Votre partenaire immobilier de confiance'
                  : 'Your trusted real estate partner',
              email: 'info@smarthomerealtor.com',
              phone: '+1 (555) 123-4567',
              quickLinks: [
                FooterLink(
                  title: currentLanguage == 'FR' ? 'Accueil' : 'Home',
                  onTap: () => _scrollToSection(0),
                ),
                FooterLink(
                  title: currentLanguage == 'FR' ? 'À Propos' : 'About',
                  onTap: () => _scrollToSection(2),
                ),
                FooterLink(
                  title: currentLanguage == 'FR' ? 'Application' : 'App',
                  onTap: () => _scrollToSection(1),
                ),
                FooterLink(
                  title: currentLanguage == 'FR' ? 'Télécharger' : 'Download',
                  onTap: () => _scrollToSection(1),
                ),
              ],
              copyright: '© 2024 SmartHome Realtor. All rights reserved.',
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildAppSection(bool isDesktop, bool isTablet) {
    return Container(
      padding: EdgeInsets.all(isDesktop ? AppSpacing.spacing12 : AppSpacing.spacing8),
      color: AppColors.white,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 1200),
        child: Column(
          children: [
            if (isDesktop || isTablet)
              Row(
                children: [
                  Expanded(
                    flex: 1,
                    child: _buildAppContent(),
                  ),
                  SizedBox(width: isDesktop ? AppSpacing.spacing12 : AppSpacing.spacing8),
                  Expanded(
                    flex: 1,
                    child: _buildAppImage(),
                  ),
                ],
              )
            else
              Column(
                children: [
                  _buildAppImage(),
                  const SizedBox(height: AppSpacing.spacing8),
                  _buildAppContent(),
                ],
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildAppContent() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          currentLanguage == 'FR' 
              ? 'À Propos de Notre Application'
              : 'About Our Application',
          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
            color: AppColors.neutralDark,
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: AppSpacing.spacing4),
        Text(
          currentLanguage == 'FR'
              ? 'Le logiciel SmartHome vous aide à choisir votre maison en toute tranquillité et confort'
              : 'SmartHome software helps you choose your home with peace of mind and comfort',
          style: Theme.of(context).textTheme.bodyLarge?.copyWith(
            color: AppColors.neutralMedium,
          ),
        ),
        const SizedBox(height: AppSpacing.spacing6),
        // Features Grid
        LayoutBuilder(
          builder: (context, constraints) {
            final crossAxisCount = constraints.maxWidth > 600 ? 2 : 1;
            return GridView.count(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              crossAxisCount: crossAxisCount,
              childAspectRatio: 2.5,
              crossAxisSpacing: AppSpacing.spacing4,
              mainAxisSpacing: AppSpacing.spacing4,
              children: [
                FeatureCard(
                  icon: Icons.search,
                  title: currentLanguage == 'FR' ? 'Recherche IA' : 'AI Search',
                ),
                FeatureCard(
                  icon: Icons.analytics,
                  title: currentLanguage == 'FR' ? 'Analyses' : 'Analytics',
                ),
                FeatureCard(
                  icon: Icons.home,
                  title: currentLanguage == 'FR' ? 'Maison Intelligente' : 'Smart Home',
                ),
                FeatureCard(
                  icon: Icons.phone_android,
                  title: currentLanguage == 'FR' ? 'App Mobile' : 'Mobile App',
                ),
              ],
            );
          },
        ),
      ],
    );
  }

  Widget _buildAppImage() {
    return Container(
      height: 300,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(AppSpacing.spacing4),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.1),
            blurRadius: 10,
            offset: const Offset(0, 5),
          ),
        ],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(AppSpacing.spacing4),
        child: Image.network(
          'https://images.unsplash.com/photo-1551650975-87deedd944c3?ixlib=rb-4.0.3&auto=format&fit=crop&w=1974&q=80',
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
    );
  }

  Widget _buildDownloadSection(bool isDesktop, bool isTablet) {
    return Container(
      padding: EdgeInsets.all(isDesktop ? AppSpacing.spacing12 : AppSpacing.spacing8),
      color: AppColors.neutralBg,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 1200),
        child: Column(
          children: [
            if (isDesktop || isTablet)
              Row(
                children: [
                  Expanded(
                    flex: 1,
                    child: _buildDownloadImage(),
                  ),
                  SizedBox(width: isDesktop ? AppSpacing.spacing12 : AppSpacing.spacing8),
                  Expanded(
                    flex: 1,
                    child: _buildDownloadContent(),
                  ),
                ],
              )
            else
              Column(
                children: [
                  _buildDownloadImage(),
                  const SizedBox(height: AppSpacing.spacing8),
                  _buildDownloadContent(),
                ],
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildDownloadImage() {
    return Container(
      height: 300,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(AppSpacing.spacing4),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.1),
            blurRadius: 10,
            offset: const Offset(0, 5),
          ),
        ],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(AppSpacing.spacing4),
        child: Image.network(
          'https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80',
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
    );
  }

  Widget _buildDownloadContent() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          currentLanguage == 'FR' 
              ? 'Téléchargez Notre Application'
              : 'Download Our App',
          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
            color: AppColors.neutralDark,
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: AppSpacing.spacing4),
        Text(
          currentLanguage == 'FR'
              ? 'Commencez avec SmartHome Realtor aujourd\'hui et découvrez l\'avenir de l\'immobilier.'
              : 'Get started with SmartHome Realtor today and experience the future of real estate.',
          style: Theme.of(context).textTheme.bodyLarge?.copyWith(
            color: AppColors.neutralMedium,
          ),
        ),
        const SizedBox(height: AppSpacing.spacing6),
        // Download Buttons
        Column(
          children: [
            AppButton(
              text: currentLanguage == 'FR' ? 'Application Web' : 'Web Application',
              type: AppButtonType.outline,
              fullWidth: true,
              icon: const Icon(Icons.web, size: 20),
              onPressed: () {
                // TODO: Open web app
              },
            ),
            const SizedBox(height: AppSpacing.spacing3),
            AppButton(
              text: currentLanguage == 'FR' ? 'Application Android' : 'Android App',
              type: AppButtonType.outline,
              fullWidth: true,
              icon: const Icon(Icons.android, size: 20),
              onPressed: () {
                // TODO: Open Play Store
              },
            ),
            const SizedBox(height: AppSpacing.spacing3),
            AppButton(
              text: currentLanguage == 'FR' ? 'Application iOS' : 'iOS App',
              type: AppButtonType.outline,
              fullWidth: true,
              icon: const Icon(Icons.phone_iphone, size: 20),
              onPressed: () {
                // TODO: Open App Store
              },
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildAboutSection(bool isDesktop, bool isTablet) {
    return Container(
      padding: EdgeInsets.all(isDesktop ? AppSpacing.spacing12 : AppSpacing.spacing8),
      color: AppColors.white,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 1200),
        child: Column(
          children: [
            if (isDesktop || isTablet)
              Row(
                children: [
                  Expanded(
                    flex: 1,
                    child: _buildAboutContent(),
                  ),
                  SizedBox(width: isDesktop ? AppSpacing.spacing12 : AppSpacing.spacing8),
                  Expanded(
                    flex: 1,
                    child: _buildAboutImage(),
                  ),
                ],
              )
            else
              Column(
                children: [
                  _buildAboutImage(),
                  const SizedBox(height: AppSpacing.spacing8),
                  _buildAboutContent(),
                ],
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildAboutContent() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          currentLanguage == 'FR' ? 'À Propos de Nous' : 'About Us',
          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
            color: AppColors.neutralDark,
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: AppSpacing.spacing4),
        Text(
          currentLanguage == 'FR'
              ? 'Nous sommes une équipe de professionnels de l\'immobilier passionnés et d\'experts en technologie dédiés à révolutionner la façon dont les gens achètent et vendent des propriétés.'
              : 'We are a team of passionate real estate professionals and technology experts dedicated to revolutionizing the way people buy and sell properties.',
          style: Theme.of(context).textTheme.bodyLarge?.copyWith(
            color: AppColors.neutralMedium,
          ),
        ),
        const SizedBox(height: AppSpacing.spacing6),
        // Stats
        LayoutBuilder(
          builder: (context, constraints) {
            final crossAxisCount = constraints.maxWidth > 600 ? 3 : 1;
            return GridView.count(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              crossAxisCount: crossAxisCount,
              childAspectRatio: 2.5,
              crossAxisSpacing: AppSpacing.spacing4,
              mainAxisSpacing: AppSpacing.spacing4,
              children: [
                StatCard(
                  value: '1000+',
                  label: currentLanguage == 'FR' ? 'Propriétés' : 'Properties',
                ),
                StatCard(
                  value: '500+',
                  label: currentLanguage == 'FR' ? 'Clients' : 'Clients',
                ),
                StatCard(
                  value: '50+',
                  label: currentLanguage == 'FR' ? 'Villes' : 'Cities',
                ),
              ],
            );
          },
        ),
      ],
    );
  }

  Widget _buildAboutImage() {
    return Container(
      height: 300,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(AppSpacing.spacing4),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.1),
            blurRadius: 10,
            offset: const Offset(0, 5),
          ),
        ],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(AppSpacing.spacing4),
        child: Image.network(
          'https://images.unsplash.com/photo-1521737711867-e3b97375f902?ixlib=rb-4.0.3&auto=format&fit=crop&w=1987&q=80',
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
    );
  }

  void _scrollToSection(int sectionIndex) {
    // TODO: Implement scroll to section
  }
}
