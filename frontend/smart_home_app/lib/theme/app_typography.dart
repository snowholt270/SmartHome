import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// SmartHome Realtor Typography System
class AppTypography {
  // Font Family
  static const String fontFamily = 'Inter';
  
  // Font Sizes
  static const double fontSizeXs = 12.0;
  static const double fontSizeSm = 14.0;
  static const double fontSizeBase = 16.0;
  static const double fontSizeLg = 18.0;
  static const double fontSizeXl = 20.0;
  static const double fontSize2xl = 24.0;
  static const double fontSize3xl = 30.0;
  static const double fontSize4xl = 36.0;
  static const double fontSize5xl = 48.0;
  
  // Font Weights
  static const FontWeight fontWeightLight = FontWeight.w300;
  static const FontWeight fontWeightNormal = FontWeight.w400;
  static const FontWeight fontWeightMedium = FontWeight.w500;
  static const FontWeight fontWeightSemiBold = FontWeight.w600;
  static const FontWeight fontWeightBold = FontWeight.w700;
  static const FontWeight fontWeightExtraBold = FontWeight.w800;
  
  // Text Styles
  static TextStyle get heading1 => GoogleFonts.inter(
    fontSize: fontSize4xl,
    fontWeight: fontWeightBold,
    height: 1.2,
  );
  
  static TextStyle get heading2 => GoogleFonts.inter(
    fontSize: fontSize3xl,
    fontWeight: fontWeightBold,
    height: 1.3,
  );
  
  static TextStyle get heading3 => GoogleFonts.inter(
    fontSize: fontSize2xl,
    fontWeight: fontWeightSemiBold,
    height: 1.4,
  );
  
  static TextStyle get heading4 => GoogleFonts.inter(
    fontSize: fontSizeXl,
    fontWeight: fontWeightSemiBold,
    height: 1.4,
  );
  
  static TextStyle get bodyLarge => GoogleFonts.inter(
    fontSize: fontSizeLg,
    fontWeight: fontWeightNormal,
    height: 1.6,
  );
  
  static TextStyle get bodyMedium => GoogleFonts.inter(
    fontSize: fontSizeBase,
    fontWeight: fontWeightNormal,
    height: 1.6,
  );
  
  static TextStyle get bodySmall => GoogleFonts.inter(
    fontSize: fontSizeSm,
    fontWeight: fontWeightNormal,
    height: 1.5,
  );
  
  static TextStyle get caption => GoogleFonts.inter(
    fontSize: fontSizeXs,
    fontWeight: fontWeightNormal,
    height: 1.4,
  );
  
  static TextStyle get button => GoogleFonts.inter(
    fontSize: fontSizeBase,
    fontWeight: fontWeightSemiBold,
    height: 1.2,
  );
  
  static TextStyle get buttonSmall => GoogleFonts.inter(
    fontSize: fontSizeSm,
    fontWeight: fontWeightSemiBold,
    height: 1.2,
  );
  
  static TextStyle get label => GoogleFonts.inter(
    fontSize: fontSizeSm,
    fontWeight: fontWeightMedium,
    height: 1.4,
  );
}




