"""
Sistema de notificações multi-canal (Email, WhatsApp, Telegram)
"""
import os
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
from models import User, Tender, Notification
from utils.email import enviar_email

class NotificationService:
    """Serviço centralizado de notificações"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def send_tender_notification(
        self,
        user: User,
        tender: Tender,
        channels: list[str] = None
    ) -> list[Notification]:
        """
        Envia notificação sobre nova licitação
        
        Args:
            user: Usuário a notificar
            tender: Licitação encontrada
            channels: Lista de canais ['email', 'whatsapp', 'telegram', 'in_app']
        """
        if channels is None:
            channels = ['email', 'in_app']  # Padrão
        
        notifications = []
        
        title = f"🎯 Nova Licitação Encontrada: {tender.title[:50]}..."
        message = self._format_tender_message(tender)
        
        for channel in channels:
            notification = self._create_notification(
                user=user,
                tender=tender,
                channel=channel,
                title=title,
                message=message
            )
            
            if channel == 'email' and user.email:
                self._send_email(user.email, title, message)
                notification.sent = True
                notification.sent_at = datetime.utcnow()
            
            elif channel == 'whatsapp' and user.phone:
                # TODO: Implementar integração WhatsApp
                notification.sent = False
            
            elif channel == 'telegram' and user.telegram_chat_id:
                # TODO: Implementar integração Telegram
                notification.sent = False
            
            elif channel == 'in_app':
                notification.sent = True
                notification.sent_at = datetime.utcnow()
            
            self.db.add(notification)
            notifications.append(notification)
        
        self.db.commit()
        return notifications
    
    def _create_notification(
        self,
        user: User,
        tender: Optional[Tender],
        channel: str,
        title: str,
        message: str
    ) -> Notification:
        """Cria registro de notificação"""
        return Notification(
            user_id=user.id,
            tender_id=tender.id if tender else None,
            type=channel,
            channel=channel,
            title=title,
            message=message,
            sent=False
        )
    
    def _format_tender_message(self, tender: Tender) -> str:
        """Formata mensagem sobre licitação"""
        message = f"""
🎯 Nova Licitação Encontrada!

📋 Título: {tender.title}

🏢 Órgão: {tender.orgao or 'Não informado'}
📍 Local: {tender.cidade or ''}, {tender.estado or ''}
💰 Valor: {tender.valor_estimado or 'Não informado'}
📄 Modalidade: {tender.modalidade or 'Não informada'}

🔗 Acesse o sistema para mais detalhes.
"""
        return message.strip()
    
    def _send_email(self, email: str, subject: str, body: str):
        """Envia email"""
        try:
            enviar_email(
                destinatario=email,
                assunto=subject,
                corpo=body
            )
        except Exception as e:
            print(f"Erro ao enviar email: {e}")
    
    def send_daily_summary(self, user: User, tenders: list[Tender]):
        """Envia resumo diário de licitações"""
        title = f"📊 Resumo Diário - {len(tenders)} novas licitações"
        message = f"""
📊 Resumo Diário de Licitações

Encontramos {len(tenders)} novas licitações que podem interessar:

"""
        for i, tender in enumerate(tenders[:10], 1):  # Top 10
            message += f"{i}. {tender.title}\n"
            message += f"   {tender.orgao or 'Órgão não informado'}\n\n"
        
        if len(tenders) > 10:
            message += f"\n... e mais {len(tenders) - 10} licitações.\n"
        
        message += "\n🔗 Acesse o sistema para ver todas."
        
        notification = self._create_notification(
            user=user,
            tender=None,
            channel='email',
            title=title,
            message=message
        )
        
        if user.email:
            self._send_email(user.email, title, message)
            notification.sent = True
            notification.sent_at = datetime.utcnow()
        
        self.db.add(notification)
        self.db.commit()
        
        return notification

