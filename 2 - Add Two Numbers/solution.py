# Definition for singly-linked list.
# class ListNode(object):
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution(object):

    def extractValue(self, l):

        '''
        :type l: [ListNode]
        :rtype: List containing the integer value (in reverse order)
        '''
        number = []

        while True:
        
            number.append(l.val)

            if l.next != None:
                l = l.next
            
            else:
                return number


    def formatOutput(self, number):

        '''
        :type number: [str] (in the inverted order)
        :rtype: [ListNode]
        '''

        l = ListNode(val = number[0])
        li = l

        for j in range(1, len(number)):

            lj = ListNode(val = number[j])
            li.next = lj
            li = lj

        return l

    def addTwoNumbers(self, l1, l2):
        """
        :type l1: Optional[ListNode]
        :type l2: Optional[ListNode]
        :rtype: Optional[ListNode]
        """
        
        # Collect the integer value of the two lists
        l1 = self.extractValue(l1)
        l2 = self.extractValue(l2)
        l1 = l1[::-1]
        l2 = l2[::-1]

        int1 = int(''.join(map(str, l1)))
        int2 = int(''.join(map(str, l2)))

        sum = str(int1 + int2)
        l3 = [int(sum[i]) for i in range(len(sum))]

        l3 = self.formatOutput(l3[::-1])

        return l3
    

# You can make faster by working on element-wise sum and carry element:

def addTwoNumbers(self, l1, l2):
       
    dummy = ListNode(0)
    current = dummy
    carry = 0

    while l1 is not None or l2 is not None or carry:

        x = l1.val if l1 is not None else 0
        y = l2.val if l2 is not None else 0

        s = x + y + carry
        carry = s // 10
        current.next = ListNode(s % 10)
        current = current.next

        if l1 is not None:
            l1 = l1.next
            
        if l2 is not None:
            l2 = l2.next

    return dummy.next