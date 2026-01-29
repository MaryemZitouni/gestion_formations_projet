"""
Utilitaires pour générer des PDFs
"""

from reportlab.lib.pagesizes import A4, letter
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
from django.http import HttpResponse


def generer_pdf_demande(demande):
    """
    Génère un PDF pour une demande de formation
    
    Explications :
    - Utilise ReportLab pour créer le PDF
    - Contient toutes les informations de la demande
    - Retourne une réponse HTTP avec le PDF
    """
    # Créer un buffer en mémoire
    buffer = BytesIO()
    
    # Créer le document PDF
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    
    # Container pour les éléments du PDF
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Style personnalisé pour le titre
    style_titre = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # Style pour les sous-titres
    style_sous_titre = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#34495e'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Style normal
    style_normal = styles['Normal']
    style_normal.fontSize = 10
    
    # ===== EN-TÊTE =====
    titre = Paragraph(f"DEMANDE DE FORMATION N° {demande.id}", style_titre)
    elements.append(titre)
    elements.append(Spacer(1, 0.5*cm))
    
    # ===== INFORMATIONS GÉNÉRALES =====
    info_generale = [
        ['Directeur:', demande.directeur.get_full_name()],
        ['Direction:', demande.directeur.direction or 'Non spécifiée'],
        ['Date de création:', demande.date_creation.strftime('%d/%m/%Y %H:%M')],
    ]
    
    if demande.date_soumission:
        info_generale.append(['Date de soumission:', demande.date_soumission.strftime('%d/%m/%Y %H:%M')])
    
    info_generale.append(['Statut:', demande.get_statut_display()])
    
    table_info = Table(info_generale, colWidths=[5*cm, 12*cm])
    table_info.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(table_info)
    elements.append(Spacer(1, 1*cm))
    
    # ===== FORMATIONS DEMANDÉES =====
    sous_titre_formations = Paragraph("FORMATIONS DEMANDÉES", style_sous_titre)
    elements.append(sous_titre_formations)
    elements.append(Spacer(1, 0.3*cm))
    
    # Données des formations
    data_formations = [['N°', 'Titre', 'Organisme', 'Durée', 'Coût/pers.']]
    
    for ligne in demande.lignes_formation.all():
        formation = ligne.formation
        data_formations.append([
            str(ligne.ordre),
            formation.titre,
            formation.organisme or 'N/A',
            f"{formation.duree_jours} jour(s)",
            f"{formation.cout_par_personne} DT"
        ])
    
    table_formations = Table(data_formations, colWidths=[1.5*cm, 7*cm, 4*cm, 2.5*cm, 2.5*cm])
    table_formations.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    elements.append(table_formations)
    elements.append(Spacer(1, 1*cm))
    
    # ===== EMPLOYÉS CONCERNÉS =====
    sous_titre_employes = Paragraph("EMPLOYÉS CONCERNÉS", style_sous_titre)
    elements.append(sous_titre_employes)
    elements.append(Spacer(1, 0.3*cm))
    
    # Données des employés
    data_employes = [['Matricule', 'Nom', 'Prénom', 'Poste', 'Email']]
    
    for emp_demande in demande.employes.all():
        employe = emp_demande.employe
        data_employes.append([
            employe.matricule,
            employe.nom,
            employe.prenom,
            employe.poste or 'N/A',
            employe.email or 'N/A'
        ])
    
    table_employes = Table(data_employes, colWidths=[2.5*cm, 3*cm, 3*cm, 4*cm, 5*cm])
    table_employes.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    elements.append(table_employes)
    elements.append(Spacer(1, 1*cm))
    
    # ===== COÛT TOTAL =====
    cout_total = 0
    for ligne in demande.lignes_formation.all():
        cout_total += ligne.cout_total()
    
    nb_employes = demande.employes.count()
    
    data_cout = [
        ['Nombre d\'employés:', str(nb_employes)],
        ['Nombre de formations:', str(demande.lignes_formation.count())],
        ['COÛT TOTAL:', f"{cout_total:.2f} DT"]
    ]
    
    table_cout = Table(data_cout, colWidths=[10*cm, 7*cm])
    table_cout.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 1), colors.HexColor('#ecf0f1')),
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#e74c3c')),
        ('TEXTCOLOR', (0, 2), (-1, 2), colors.whitesmoke),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 1), 11),
        ('FONTSIZE', (0, 2), (-1, 2), 13),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(table_cout)
    
    # ===== COMMENTAIRE DU RESPONSABLE =====
    if demande.commentaire_responsable:
        elements.append(Spacer(1, 1*cm))
        sous_titre_commentaire = Paragraph("COMMENTAIRE DU RESPONSABLE", style_sous_titre)
        elements.append(sous_titre_commentaire)
        elements.append(Spacer(1, 0.3*cm))
        
        commentaire = Paragraph(demande.commentaire_responsable, style_normal)
        elements.append(commentaire)
    
    # Générer le PDF
    doc.build(elements)
    
    # Récupérer le contenu du buffer
    pdf = buffer.getvalue()
    buffer.close()
    
    # Créer la réponse HTTP
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="demande_formation_{demande.id}.pdf"'
    response.write(pdf)
    
    return response