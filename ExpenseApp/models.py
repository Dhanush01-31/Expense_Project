from django.db import models
from django.contrib.auth.models import User,Group


# Create your models here.
class claims(models.Model):
        CLAIM_TYPES = [('TRAVEL','Travel'),
                       ('INVENTORY','Inventory'),
                       ('SUPPLIES','Office Supplies'),
                       ('OTHERS','Others')
                       ]

        STATUS = [('APPROVED','Approved'),
                  ('DRAFT','Draft'),
                  ('MANAGER_PENDING','Manager Pending'),
                  ('FINANCE_PENDING','Finance Pending'),
                  ('REJECTED','Rejected'),
                  ]

        claim_title = models.CharField(max_length=50,null=False)

        amount = models.DecimalField(max_digits=10,decimal_places=2,null=False)

        claim_type = models.CharField(choices=CLAIM_TYPES,max_length=16,null=False)

        status = models.CharField(choices=STATUS,max_length=16,null=False)

        description = models.TextField(null=False)

        user = models.ForeignKey(User,on_delete=models.CASCADE,related_name='Submitted_by')

        manager_approved=models.ForeignKey(User,on_delete=models.CASCADE,related_name='manager_approved',null=True)

        finance_approved=models.ForeignKey(User,on_delete=models.CASCADE,related_name='finance_approved',null=True)

        created_at = models.DateTimeField(auto_now_add=True)

        def __str__(self):
            return f"Claim_id : {self.id} | Claim_title : {self.claim_title} | Amount : {self.amount} | Claim type : {self.claim_type}"    