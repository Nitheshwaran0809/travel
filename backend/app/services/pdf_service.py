"""
PDF export service for itineraries
"""

import os
from typing import Optional
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app.db.models import Itinerary, ItineraryDay, Activity, Hotel
from app.core.config import settings


class PDFService:
    """Service for generating PDF exports of itineraries"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#2563eb'),
            alignment=1  # Center alignment
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#1e40af'),
            borderWidth=1,
            borderColor=colors.HexColor('#e5e7eb'),
            borderPadding=5
        ))
        
        self.styles.add(ParagraphStyle(
            name='ActivityTitle',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceBefore=10,
            spaceAfter=5,
            textColor=colors.HexColor('#374151'),
            fontName='Helvetica-Bold'
        ))
    
    def generate_itinerary_pdf(self, db: Session, itinerary_id: int, user_id: int) -> Optional[str]:
        """Generate PDF for an itinerary"""
        
        # Get itinerary with all related data
        itinerary = db.query(Itinerary).filter(
            Itinerary.id == itinerary_id,
            Itinerary.user_id == user_id
        ).first()
        
        if not itinerary:
            return None
        
        # Create filename
        safe_destination = "".join(c for c in itinerary.destination if c.isalnum() or c in (' ', '-', '_')).rstrip()
        filename = f"itinerary_{safe_destination}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join(settings.PDF_STORAGE_PATH, filename)
        
        # Ensure directory exists
        os.makedirs(settings.PDF_STORAGE_PATH, exist_ok=True)
        
        # Create PDF document
        doc = SimpleDocTemplate(filepath, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        # Build content
        story = []
        
        # Title page
        story.extend(self._create_title_page(itinerary))
        story.append(PageBreak())
        
        # Trip overview
        story.extend(self._create_overview_section(itinerary))
        
        # Daily itinerary
        story.extend(self._create_daily_itinerary(itinerary))
        
        # Hotel recommendations
        if itinerary.hotels:
            story.extend(self._create_hotels_section(itinerary.hotels))
        
        # Budget breakdown
        story.extend(self._create_budget_section(itinerary))
        
        # Travel tips
        story.extend(self._create_tips_section())
        
        # Build PDF
        doc.build(story)
        
        return filename
    
    def _create_title_page(self, itinerary: Itinerary) -> list:
        """Create title page content"""
        content = []
        
        # Main title
        title = f"Travel Itinerary: {itinerary.destination}"
        content.append(Paragraph(title, self.styles['CustomTitle']))
        content.append(Spacer(1, 0.5*inch))
        
        # Trip details table
        trip_data = [
            ['Destination:', itinerary.destination],
            ['Duration:', f"{itinerary.duration_days} days"],
            ['Budget Range:', itinerary.budget_range.title()],
            ['Travelers:', str(itinerary.number_of_travelers)],
            ['Interests:', ', '.join(itinerary.interests)],
            ['Generated:', datetime.now().strftime('%B %d, %Y')]
        ]
        
        if itinerary.start_date:
            trip_data.insert(2, ['Start Date:', itinerary.start_date.strftime('%B %d, %Y')])
        if itinerary.end_date:
            trip_data.insert(3, ['End Date:', itinerary.end_date.strftime('%B %d, %Y')])
        
        trip_table = Table(trip_data, colWidths=[2*inch, 4*inch])
        trip_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey)
        ]))
        
        content.append(trip_table)
        content.append(Spacer(1, 1*inch))
        
        # Tagline
        tagline = Paragraph("Smarter travel, your way.", self.styles['Normal'])
        content.append(tagline)
        
        return content
    
    def _create_overview_section(self, itinerary: Itinerary) -> list:
        """Create trip overview section"""
        content = []
        
        content.append(Paragraph("Trip Overview", self.styles['SectionHeader']))
        
        overview_text = f"""
        This {itinerary.duration_days}-day itinerary for {itinerary.destination} has been carefully crafted 
        to match your interests in {', '.join(itinerary.interests)}. The plan is designed for 
        {itinerary.number_of_travelers} traveler{'s' if itinerary.number_of_travelers > 1 else ''} 
        with a {itinerary.budget_range} budget range.
        """
        
        content.append(Paragraph(overview_text, self.styles['Normal']))
        content.append(Spacer(1, 0.3*inch))
        
        return content
    
    def _create_daily_itinerary(self, itinerary: Itinerary) -> list:
        """Create daily itinerary section"""
        content = []
        
        content.append(Paragraph("Daily Itinerary", self.styles['SectionHeader']))
        
        for day in sorted(itinerary.days, key=lambda x: x.day_number):
            content.extend(self._create_day_content(day))
        
        return content
    
    def _create_day_content(self, day: ItineraryDay) -> list:
        """Create content for a single day"""
        content = []
        
        # Day header
        day_title = f"Day {day.day_number}"
        if day.theme:
            day_title += f": {day.theme}"
        
        content.append(Paragraph(day_title, self.styles['Heading3']))
        
        if day.notes:
            content.append(Paragraph(day.notes, self.styles['Normal']))
        
        content.append(Spacer(1, 0.2*inch))
        
        # Activities table
        if day.activities:
            activities_data = [['Time', 'Activity', 'Location', 'Duration', 'Cost']]
            
            for activity in sorted(day.activities, key=lambda x: x.start_time or '00:00'):
                time_str = f"{activity.start_time or 'TBD'}"
                if activity.end_time:
                    time_str += f" - {activity.end_time}"
                
                duration_str = f"{activity.duration_hours or 'N/A'} hrs" if activity.duration_hours else 'N/A'
                cost_str = f"${activity.estimated_cost or 0:.0f}" if activity.estimated_cost else 'Free'
                
                activities_data.append([
                    time_str,
                    activity.name,
                    activity.location or 'TBD',
                    duration_str,
                    cost_str
                ])
            
            activities_table = Table(activities_data, colWidths=[1*inch, 2.5*inch, 1.5*inch, 0.8*inch, 0.7*inch])
            activities_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f3f4f6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#374151')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            
            content.append(activities_table)
        
        content.append(Spacer(1, 0.3*inch))
        
        return content
    
    def _create_hotels_section(self, hotels: list) -> list:
        """Create hotels section"""
        content = []
        
        content.append(Paragraph("Recommended Hotels", self.styles['SectionHeader']))
        
        for hotel in hotels:
            content.append(Paragraph(hotel.name, self.styles['ActivityTitle']))
            
            hotel_info = []
            if hotel.location:
                hotel_info.append(f"Location: {hotel.location}")
            if hotel.price_range:
                hotel_info.append(f"Price Range: {hotel.price_range}")
            if hotel.rating:
                hotel_info.append(f"Rating: {hotel.rating}/5 stars")
            if hotel.price_per_night:
                hotel_info.append(f"Price: ${hotel.price_per_night:.0f}/night")
            
            if hotel_info:
                content.append(Paragraph(" | ".join(hotel_info), self.styles['Normal']))
            
            if hotel.description:
                content.append(Paragraph(hotel.description, self.styles['Normal']))
            
            if hotel.amenities:
                amenities_text = f"Amenities: {', '.join(hotel.amenities)}"
                content.append(Paragraph(amenities_text, self.styles['Normal']))
            
            content.append(Spacer(1, 0.2*inch))
        
        return content
    
    def _create_budget_section(self, itinerary: Itinerary) -> list:
        """Create budget breakdown section"""
        content = []
        
        content.append(Paragraph("Budget Estimate", self.styles['SectionHeader']))
        
        # Calculate estimated costs
        total_activities = sum(
            (activity.estimated_cost or 0) * itinerary.number_of_travelers
            for day in itinerary.days
            for activity in day.activities
        )
        
        avg_hotel_cost = 0
        if itinerary.hotels:
            avg_hotel_cost = sum(hotel.price_per_night or 0 for hotel in itinerary.hotels) / len(itinerary.hotels)
        
        total_accommodation = avg_hotel_cost * itinerary.duration_days
        
        # Estimate food and transport
        daily_food = {'low': 30, 'medium': 60, 'high': 120, 'custom': 60}.get(itinerary.budget_range, 60)
        total_food = daily_food * itinerary.duration_days * itinerary.number_of_travelers
        
        transport_cost = {'low': 20, 'medium': 50, 'high': 100, 'custom': 50}.get(itinerary.budget_range, 50)
        transport_cost *= itinerary.number_of_travelers
        
        miscellaneous = (total_activities + total_food) * 0.1
        
        budget_data = [
            ['Category', 'Amount (USD)'],
            ['Activities & Attractions', f"${total_activities:.0f}"],
            ['Accommodation', f"${total_accommodation:.0f}"],
            ['Food & Dining', f"${total_food:.0f}"],
            ['Transportation', f"${transport_cost:.0f}"],
            ['Miscellaneous (10%)', f"${miscellaneous:.0f}"],
            ['', ''],
            ['Total Trip Cost', f"${total_activities + total_accommodation + total_food + transport_cost + miscellaneous:.0f}"],
            ['Cost per Person', f"${(total_activities + total_food + transport_cost + miscellaneous) / itinerary.number_of_travelers + total_accommodation / itinerary.number_of_travelers:.0f}"]
        ]
        
        budget_table = Table(budget_data, colWidths=[3*inch, 2*inch])
        budget_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f3f4f6')),
            ('BACKGROUND', (0, -2), (-1, -1), colors.HexColor('#e5e7eb')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#374151')),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, -2), (-1, -1), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -3), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -3), 1, colors.lightgrey),
            ('LINEBELOW', (0, -2), (-1, -2), 2, colors.black)
        ]))
        
        content.append(budget_table)
        content.append(Spacer(1, 0.3*inch))
        
        # Budget note
        note_text = """
        <b>Note:</b> This budget estimate is based on average costs and your selected preferences. 
        Actual costs may vary depending on season, availability, and personal choices. 
        It's recommended to add a 15-20% buffer for unexpected expenses.
        """
        content.append(Paragraph(note_text, self.styles['Normal']))
        
        return content
    
    def _create_tips_section(self) -> list:
        """Create travel tips section"""
        content = []
        
        content.append(Paragraph("Travel Tips", self.styles['SectionHeader']))
        
        tips = [
            "Book accommodations and popular attractions in advance, especially during peak season.",
            "Keep digital and physical copies of important documents (passport, tickets, reservations).",
            "Research local customs, tipping practices, and basic phrases in the local language.",
            "Pack weather-appropriate clothing and comfortable walking shoes.",
            "Inform your bank about travel plans to avoid card blocks.",
            "Consider travel insurance for peace of mind.",
            "Download offline maps and translation apps before departure.",
            "Keep emergency contacts and embassy information handy.",
            "Stay flexible - some of the best travel experiences are unplanned!",
            "Take time to rest and enjoy the moment rather than rushing through activities."
        ]
        
        for tip in tips:
            content.append(Paragraph(f"• {tip}", self.styles['Normal']))
        
        content.append(Spacer(1, 0.3*inch))
        
        return content


# Global instance
pdf_service = PDFService()
