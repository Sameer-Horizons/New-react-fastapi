import React, { useState, useEffect } from 'react';

const Msg = ({ filePath }) => {
  const [htmlContent, setHtmlContent] = useState('');
  const chatPageUrl = 'http://localhost:8000/static/chat.html'; 
 

  return (
    <>

     <iframe
        src={chatPageUrl}
        title="WebSocket Chat Frame"
        width="100%"
        height="500px"
        frameBorder="0"
      ></iframe>
    </>
  );
};

export default Msg;
