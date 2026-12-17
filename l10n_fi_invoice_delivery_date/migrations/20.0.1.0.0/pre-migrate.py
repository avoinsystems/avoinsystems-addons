def migrate(cr, version):
    cr.execute(
        """
        UPDATE account_move
           SET delivery_date = date_delivered
         WHERE delivery_date IS NULL
           AND date_delivered IS NOT NULL
        """
    )
